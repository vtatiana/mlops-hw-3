import asyncio
import json
import time
import httpx
from pathlib import Path

BASE= "http://localhost:8000"

async def one_request(client, idx, timeout= 30):
    t0= time.time()
    body= {"session_id": f"load-{idx}", "text": "привет", "idempotency_key": f"load-{idx}"}
    try:
        r= await client.post(f"{BASE}/chat", json=body, timeout=timeout)
        rid= r.json()["request_id"]
        ttft= None
        async with client.stream("GET", f"{BASE}/stream/{rid}", timeout=timeout) as resp:
            async for line in resp.aiter_lines():
                if line.startswith("data:") and "text" in line and ttft is None:
                    ttft= time.time() -t0
                if line.startswith("data:") and "done" in line:
                    break
        total= time.time() -t0
        return   {"ttft": ttft, "total": total, "ok": True}
    except Exception as e:
        return   {"error": f"{type(e).__name__}: {e}", "ok": False}

async def run_level(concurrency, n= 30):
    limits= httpx.Limits(max_connections= concurrency *2, max_keepalive_connections= concurrency *2)
    async with httpx.AsyncClient(timeout=30, limits=limits) as client:
        sem= asyncio.Semaphore(concurrency)
        async def task(i):
            async with sem:
                return   await one_request(client, i)
        results= await asyncio.gather(*[task(i) for i in range(n)])
    return   results

async def main():
    out= {}
    for c in [1, 4, 8]:
        res= await run_level(c, 30)
        out[c]= res
        ok= sum(1 for r in res if r.get("ok"))
        print(f"concurrency {c}: ok {ok}/{len(res)}")
    Path("/app/results/load_results.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=2), encoding= "utf-8"
    )
    print("нагрузка выполнена")

if __name__== "__main__":
    asyncio.run(main())
