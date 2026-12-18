import json
from pathlib import Path

TRACE_DIR= Path("/app/traces")

def summarize_traces():
    total= 0
    done= 0
    cancelled= 0
    error= 0
    limit= 0
    ttfts= []
    totals= []
    for p in TRACE_DIR.glob("*.json"):
        try:
            data= json.loads(p.read_text(encoding= "utf-8"))
        except Exception:
            continue
        total += 1
        statuses= [e["data"].get("status") for e in data.get("events", []) if e.get("name") == "status"]
        if "done" in statuses:
            done += 1
        elif "cancelled" in statuses:
            cancelled += 1
        elif "error" in statuses:
            error += 1
        if "limit" in [e.get("name") for e in data.get("events", [])]:
            limit += 1
        for e in data.get("events", []):
            if e.get("name") == "metrics":
                if e["data"].get("ttft_ms") is not None:
                    ttfts.append(e["data"]["ttft_ms"])
                if e["data"].get("total_ms") is not None:
                    totals.append(e["data"]["total_ms"])
    return   {
        "total": total,
        "done": done,
        "cancelled": cancelled,
        "error": error,
        "limit": limit,
        "ttft_avg_ms": round(sum(ttfts) /len(ttfts), 2) if ttfts else None,
        "total_avg_ms": round(sum(totals) /len(totals), 2) if totals else None,
    }

if __name__== "__main__":
    print(summarize_traces())
