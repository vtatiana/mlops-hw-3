import json
import time
import uuid
from pathlib import Path

TRACE_DIR= Path("/app/traces")
TRACE_DIR.mkdir(parents=True, exist_ok=True)

class Tracer:
    def __init__(self, request_id):
        self.request_id= request_id
        self.events= []
        self.start= time.time()
        self.first_delta_at= None
        self.prompt_tokens= 0
        self.completion_tokens= 0
        self.cost_rub= 0.0

    def add(self, name, data= None):
        self.events.append({
            "t": round(time.time() -self.start, 4),
            "name": name,
            "data": data or {},
        })

    def mark_first_delta(self):
        if self.first_delta_at is None:
            self.first_delta_at= round(time.time() -self.start, 4)

    def add_tokens(self, prompt_tokens= 0, completion_tokens= 0, cost_rub= 0.0):
        self.prompt_tokens += prompt_tokens
        self.completion_tokens += completion_tokens
        self.cost_rub += cost_rub

    def finish(self):
        total_ms= round((time.time() -self.start) *1000, 2)
        ttft_ms= round(self.first_delta_at *1000, 2) if self.first_delta_at is not None else None
        self.events.append({
            "t": round(time.time() -self.start, 4),
            "name": "metrics",
            "data": {
                "ttft_ms": ttft_ms,
                "total_ms": total_ms,
                "prompt_tokens": self.prompt_tokens,
                "completion_tokens": self.completion_tokens,
                "cost_rub": self.cost_rub,
            },
        })

    def save(self):
        path= TRACE_DIR / f"{self.request_id}.json"
        path.write_text(json.dumps({
            "request_id": self.request_id,
            "events": self.events,
        }, ensure_ascii=False, indent=2), encoding= "utf-8")
        return   str(path)

def new_tracer():
    return   Tracer(str(uuid.uuid4()))
