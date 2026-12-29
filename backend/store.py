import json
import os
import sqlite3
from pathlib import Path
from contextlib import contextmanager

DATA = Path(__file__).resolve().parents[1] / "data" / "kb.json"

@contextmanager
def connection():
    url = os.getenv("DATABASE_URL")
    if url:
        import psycopg
        conn = psycopg.connect(url)
    else:
        conn = sqlite3.connect(os.getenv("SQLITE_PATH", "zellijdesk.db"))
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

def sql(conn, statement, params=()):
    if os.getenv("DATABASE_URL"):
        statement = statement.replace("?", "%s")
    return conn.execute(statement, params)

def init():
    with connection() as conn:
        for table in ("tickets","documents","audit"):
            sql(conn, f"CREATE TABLE IF NOT EXISTS {table} (id TEXT PRIMARY KEY, payload TEXT NOT NULL)")
        for doc in json.loads(DATA.read_text()):
            sql(conn,"INSERT INTO documents (id,payload) VALUES (?,?) ON CONFLICT(id) DO NOTHING",(doc["id"],json.dumps(doc)))

def get(table, id):
    with connection() as conn:
        row=sql(conn,f"SELECT payload FROM {table} WHERE id=?",(id,)).fetchone()
        return json.loads(row[0]) if row else None

def list_items(table):
    with connection() as conn:
        return [json.loads(r[0]) for r in sql(conn,f"SELECT payload FROM {table} ORDER BY id").fetchall()]

def put(table, item):
    with connection() as conn:
        sql(conn,f"INSERT INTO {table} (id,payload) VALUES (?,?) ON CONFLICT(id) DO UPDATE SET payload=excluded.payload",(item["id"],json.dumps(item)))

def transition_ticket(id, expected, updated):
    # Atomic compare-and-swap prevents simultaneous repeated approval.
    with connection() as conn:
        cur=sql(conn,"UPDATE tickets SET payload=? WHERE id=? AND payload=?",(json.dumps(updated),id,json.dumps(expected)))
        return cur.rowcount == 1
