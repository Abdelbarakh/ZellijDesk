import os
import uuid
import json
import secrets
from datetime import datetime, timezone
from contextlib import asynccontextmanager
from typing import Annotated
from io import BytesIO

import httpx
from fastapi import FastAPI, Header, HTTPException, Depends, Request
from pydantic import BaseModel, Field
from pypdf import PdfReader
from . import store
from .engine import analyze, INJECTION

def now(): return datetime.now(timezone.utc).isoformat()
def uid(prefix): return prefix + "-" + uuid.uuid4().hex[:12]
def audit(action, actor, target):
    store.put("audit",{"id":uid("EV"),"action":action,"actor":actor,"target":target,"time":now()})

@asynccontextmanager
async def lifespan(app):
    store.init()
    yield

app = FastAPI(title="ZellijDesk API",version="0.1.0",lifespan=lifespan)

def role(x_api_key: Annotated[str | None, Header()] = None):
    for name in ("admin","agent","employee"):
        key=os.getenv(name.upper()+"_API_KEY")
        if key and x_api_key and secrets.compare_digest(key,x_api_key):
            return name
    raise HTTPException(401,"Valid X-API-Key required")

def staff(actor=Depends(role)):
    if actor not in ("admin","agent"): raise HTTPException(403,"Agent access required")
    return actor

def admin(actor=Depends(role)):
    if actor != "admin": raise HTTPException(403,"Admin access required")
    return actor

class TicketIn(BaseModel):
    title: str = Field(min_length=3,max_length=150)
    description: str = Field(min_length=3,max_length=4000)

class DocumentIn(BaseModel):
    title: str = Field(min_length=3,max_length=150)
    category: str = Field(default="General",max_length=60)
    text: str = Field(min_length=10,max_length=50000)

@app.get("/api/health")
def health(): return {"status":"ok","mode":os.getenv("LLM_MODE","extractive"),"vector_backend":"qdrant" if os.getenv("QDRANT_URL") else "local-hash"}

@app.get("/api/tickets")
def tickets(actor=Depends(staff)): return sorted(store.list_items("tickets"),key=lambda x:x["created_at"],reverse=True)

@app.post("/api/tickets",status_code=201)
def create(body:TicketIn,actor=Depends(role)):
    try: result=analyze(body.title+" "+body.description,store.list_items("documents"))
    except (httpx.HTTPError,ValueError,KeyError):
        raise HTTPException(503,"Retrieval or generation unavailable; retry or contact support")
    ticket={"id":uid("IT"),**body.model_dump(),**result,"status":"needs_review","workflow":"not_sent","created_at":now()}
    store.put("tickets",ticket); audit("created",actor,ticket["id"])
    return ticket

@app.post("/api/tickets/{id}/approve")
def approve(id:str,actor=Depends(staff)):
    t=store.get("tickets",id)
    if not t: raise HTTPException(404,"Ticket not found")
    if t["status"]!="needs_review" or t["decision"]!="draft": raise HTTPException(409,"Only pending grounded drafts can be approved")
    updated={**t,"status":"approved","workflow":"not_configured"}
    url=os.getenv("N8N_WEBHOOK_URL")
    if url: updated["workflow"]="dispatching"
    if not store.transition_ticket(id,t,updated): raise HTTPException(409,"Ticket already changed")
    audit("approved",actor,id)
    if url:
        try:
            response=httpx.post(url,headers={"X-Desk-Webhook-Key":os.environ["N8N_WEBHOOK_KEY"],"Idempotency-Key":id},json={"ticket_id":id,"category":t["category"],"priority":t["priority"],"event":"ticket.approved"},timeout=10)
            response.raise_for_status(); updated={**updated,"workflow":"accepted"}
        except (httpx.HTTPError,KeyError): updated={**updated,"workflow":"failed"}
        store.put("tickets",updated); audit("workflow_"+updated["workflow"],actor,id)
    return updated

@app.post("/api/tickets/{id}/escalate")
def escalate(id:str,actor=Depends(staff)):
    t=store.get("tickets",id)
    if not t: raise HTTPException(404,"Ticket not found")
    if t["status"]!="needs_review": raise HTTPException(409,"Ticket already reviewed")
    updated={**t,"status":"escalated"}
    if not store.transition_ticket(id,t,updated): raise HTTPException(409,"Ticket already changed")
    audit("escalated",actor,id); return updated

@app.get("/api/documents")
def documents(actor=Depends(staff)): return store.list_items("documents")

def save_doc(doc,actor):
    if INJECTION.search(doc["text"]): raise HTTPException(400,"Possible instruction override; document rejected")
    result={"id":uid("KB"),**doc}
    store.put("documents",result); audit("document_added",actor,result["id"]); return result

@app.post("/api/documents",status_code=201)
def add_doc(body:DocumentIn,actor=Depends(admin)): return save_doc(body.model_dump(),actor)

@app.post("/api/documents/pdf",status_code=201)
async def add_pdf(request:Request, title:str, actor=Depends(admin)):
    if not 3<=len(title)<=150: raise HTTPException(400,"Invalid title")
    contents=bytearray()
    async for chunk in request.stream():
        contents.extend(chunk)
        if len(contents)>2_000_000: raise HTTPException(413,"PDF exceeds 2 MB")
    try:
        pdf=PdfReader(BytesIO(contents))
        if pdf.is_encrypted or len(pdf.pages)>50: raise ValueError()
        text="\n".join(p.extract_text() or "" for p in pdf.pages)
        body=DocumentIn(title=title,text=text)
    except Exception: raise HTTPException(400,"Unreadable, encrypted, oversized or empty PDF")
    return save_doc(body.model_dump(),actor)

@app.get("/api/audit")
def events(actor=Depends(staff)): return sorted(store.list_items("audit"),key=lambda x:x["time"],reverse=True)

@app.get("/api/metrics")
def metrics(actor=Depends(staff)):
    ts=store.list_items("tickets")
    return {"total":len(ts),"pending":sum(t["status"]=="needs_review" for t in ts),"approved":sum(t["status"]=="approved" for t in ts),"escalated":sum(t["status"]=="escalated" for t in ts),"mean_latency_ms":round(sum(t["latency_ms"] for t in ts)/max(1,len(ts)),2),"webhook_accepted":sum(t["workflow"]=="accepted" for t in ts)}
