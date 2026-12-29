"""Repeatable offline evaluation; no cloud requests or model claims."""
import json
import os
import statistics
from pathlib import Path
from .engine import analyze, retrieve, triage

def evaluate():
    for key in ("QDRANT_URL","EMBEDDING_MODE","LLM_MODE","CHUNKER"):
        os.environ.pop(key,None)
    root=Path(__file__).resolve().parents[1]
    docs=json.loads((root/"data/kb.json").read_text())
    cases=json.loads((root/"data/evaluation.json").read_text())
    expected=[c["category"] for c in cases]
    predicted=[triage(c["query"])[0] for c in cases]
    hits=[retrieve(c["query"],docs) for c in cases]
    outputs=[analyze(c["query"],docs) for c in cases]
    n=len(cases)
    classes=set(expected)|set(predicted)
    f1=[]
    for label in classes:
        tp=sum(a==b==label for a,b in zip(expected,predicted))
        fp=sum(a!=label and b==label for a,b in zip(expected,predicted))
        fn=sum(a==label and b!=label for a,b in zip(expected,predicted))
        f1.append(2*tp/max(1,2*tp+fp+fn))
    return {"cases":n,"documents":len(docs),"classification_accuracy":round(sum(a==b for a,b in zip(expected,predicted))/n,4),"macro_f1":round(statistics.mean(f1),4),"recall_at_3":round(sum(c["source"] in [d["id"] for d in h] for c,h in zip(cases,hits))/n,4),"top1_accuracy":round(sum(h and h[0]["id"]==c["source"] for c,h in zip(cases,hits))/n,4),"mean_latency_ms":round(statistics.mean(o["latency_ms"] for o in outputs),3),"drafts":sum(o["decision"]=="draft" for o in outputs),"escalations":sum(o["decision"]=="escalate" for o in outputs),"security_cases_escalated":sum(o["decision"]=="escalate" for c,o in zip(cases,outputs) if c["category"]=="Security")}
if __name__=="__main__": print(json.dumps(evaluate(),indent=2))
