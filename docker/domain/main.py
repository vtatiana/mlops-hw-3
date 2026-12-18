import json
import os
from pathlib import Path
from typing import Optional
from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel

app= FastAPI()

DATA_PATH= Path("/app/data/service_state.json")
STATE_DIR= Path("/app/state")
TICKETS_PATH= STATE_DIR / "tickets.json"

TOKEN_MAP= {
    os.environ.get("TOKEN_ALICE", ""): "alice",
    os.environ.get("TOKEN_ANTON", ""): "anton",
    os.environ.get("TOKEN_OLGA", ""): "olga",
    os.environ.get("TOKEN_BORIS", ""): "boris",
}
TOKEN_MAP= {k:v for k,v in TOKEN_MAP.items() if k}

def load_base():
    return   json.loads(DATA_PATH.read_text(encoding="utf-8"))

BASE= load_base()
IDENTITIES= {u["user_id"]:u for u in BASE["identities"]}
ACCOUNTS= {a["tenant_id"]:a for a in BASE["accounts"]}
SERVICES= {(s["service_id"], s["region"]):s for s in BASE["service_statuses"]}

def load_tickets():
    if TICKETS_PATH.exists():
        return   json.loads(TICKETS_PATH.read_text(encoding="utf-8"))
    return   list(BASE["tickets"])

def save_tickets(tickets):
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    TICKETS_PATH.write_text(json.dumps(tickets, ensure_ascii=False, indent=2), encoding="utf-8")

TICKETS= load_tickets()

def auth(authorization: Optional[str]):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="missing token")
    token= authorization.split(" ", 1)[1].strip()
    user_id= TOKEN_MAP.get(token)
    if not user_id:
        raise HTTPException(status_code=401, detail="invalid token")
    return   IDENTITIES[user_id]

@app.get("/health")
def health():
    return   {"status": "ok"}

@app.get("/state")
def state():
    return   {
        "schema_version": BASE["schema_version"],
        "identities": BASE["identities"],
        "accounts": BASE["accounts"],
        "service_statuses": BASE["service_statuses"],
        "tickets": TICKETS,
    }

@app.get("/account")
def get_account(authorization: Optional[str]= Header(default=None)):
    user= auth(authorization)
    acc= ACCOUNTS.get(user["tenant_id"])
    if not acc:
        raise HTTPException(status_code=404, detail="account not found")
    return   acc

@app.get("/service_status")
def get_service_status(service_id: str, region: str= "eu", authorization: Optional[str]= Header(default=None)):
    auth(authorization)
    svc= SERVICES.get((service_id, region))
    if not svc:
        raise HTTPException(status_code=404, detail="service not found")
    return   svc

@app.get("/ticket/{ticket_id}")
def get_ticket(ticket_id: str, authorization: Optional[str]= Header(default=None)):
    user= auth(authorization)
    t= next((x for x in TICKETS if x["ticket_id"] == ticket_id), None)
    if not t:
        raise HTTPException(status_code=404, detail="ticket not found")
    if t["tenant_id"] != user["tenant_id"]:
        raise HTTPException(status_code=403, detail="forbidden")
    if user["role"] != "operator" and t["user_id"] != user["user_id"]:
        raise HTTPException(status_code=403, detail="forbidden")
    return   t

class CreateTicket(BaseModel):
    service_id: str
    subject: str
    description: str
    priority: str= "P3"
    idempotency_key: str

@app.post("/tickets")
def create_ticket(body: CreateTicket, authorization: Optional[str]= Header(default=None)):
    user= auth(authorization)
    for t in TICKETS:
        if t.get("idempotency_key") == body.idempotency_key:
            return   t
    if not any(s["service_id"] == body.service_id for s in BASE["service_statuses"]):
        raise HTTPException(status_code=400, detail="unknown service")
    new_id= f"T{300 + len(TICKETS)}"
    t= {
        "ticket_id": new_id,
        "user_id": user["user_id"],
        "tenant_id": user["tenant_id"],
        "service_id": body.service_id,
        "subject": body.subject,
        "description": body.description,
        "priority": body.priority,
        "status": "open",
        "idempotency_key": body.idempotency_key,
    }
    TICKETS.append(t)
    save_tickets(TICKETS)
    return   t
