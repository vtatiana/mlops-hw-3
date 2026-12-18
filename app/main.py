import asyncio
import uuid
from fastapi import FastAPI, Header, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from app.requests import create_request, get_request, cancel_request, get_by_idempotency, save_idempotency
from app.llm.fake_client import fake_chat
from app.trace import Tracer

app= FastAPI()

class ChatIn(BaseModel):
    session_id: str
    text: str
    idempotency_key: str

async def run_agent_async(st, user, text):
    tracer= Tracer(st.request_id)
    try:
        st.status= "running"
        tracer.add("status", {"status": "running"})
        await st.queue.put({"event": "status", "data": {"status": "running"}})
        for i in range(3):
            if st.cancelled:
                st.status= "cancelled"
                tracer.add("status", {"status": "cancelled"})
                await st.queue.put({"event": "status", "data": {"status": "cancelled"}})
                return
            await asyncio.sleep(0.2)
            chunk= f"часть {i +1} "
            if i == 0:
                tracer.mark_first_delta()
            await st.queue.put({"event": "delta", "data": {"text": chunk}})
        st.status= "done"
        tracer.add("status", {"status": "done"})
        await st.queue.put({"event": "status", "data": {"status": "done"}})
    except asyncio.CancelledError:
        st.status= "cancelled"
        tracer.add("status", {"status": "cancelled"})
        await st.queue.put({"event": "status", "data": {"status": "cancelled"}})
    except Exception as e:
        st.status= "error"
        tracer.add("status", {"status": "error", "detail": str(e)})
        await st.queue.put({"event": "status", "data": {"status": "error", "detail": str(e)}})
    finally:
        tracer.finish()
        tracer.save()

@app.get("/health")
def health():
    return   {"status": "ok"}

@app.post("/chat")
async def chat(body: ChatIn, authorization: str= Header(default="")):
    existing= get_by_idempotency(body.idempotency_key)
    if existing:
        return   {"request_id": existing}
    rid= str(uuid.uuid4())
    st= create_request(rid)
    user= {"user_id": "alice", "tenant_id": "aurora", "role": "user"}
    st.task= asyncio.create_task(run_agent_async(st, user, body.text))
    save_idempotency(body.idempotency_key, rid)
    return   {"request_id": rid}

@app.get("/stream/{request_id}")
async def stream(request_id: str):
    st= get_request(request_id)
    if not st:
        raise HTTPException(status_code=404, detail="not found")
    async def gen():
        while True:
            item= await st.queue.get()
            yield f"event: {item['event']}\ndata: {item['data']}\n\n"
            if item["event"] == "status" and item["data"]["status"] in ("done", "cancelled", "error"):
                break
    return   StreamingResponse(gen(), media_type= "text/event-stream")

@app.post("/cancel/{request_id}")
def cancel(request_id: str):
    ok= cancel_request(request_id)
    if not ok:
        raise HTTPException(status_code=404, detail="not found")
    return   {"status": "cancelled"}
