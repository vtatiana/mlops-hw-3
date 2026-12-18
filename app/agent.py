from app.llm.fake_client import fake_chat
from app.tools.domain import tool_get_account, tool_get_service_status, tool_get_ticket, tool_create_ticket
from app.tools.knowledge import tool_search_knowledge
from app.trace import Tracer

MAX_STEPS= 8
MAX_TOOL_CALLS= 6

CONFIG_TOPK= {
    "baseline": 5,
    "candidate": 3,
}

def run_agent(user, token, messages, mode= "text", tracer= None, config= "baseline"):
    if tracer is None:
        tracer= Tracer("no-id")
    top_k= CONFIG_TOPK.get(config, 5)
    tool_calls_count= 0
    for step in range(MAX_STEPS):
        tracer.add("llm_start", {"step": step, "mode": mode, "config": config})
        resp= fake_chat(messages, mode= mode if step== 0 else "text")
        tracer.add("llm_end", {"step": step})
        if resp.get("tool_calls"):
            for tc in resp["tool_calls"]:
                if tool_calls_count >= MAX_TOOL_CALLS:
                    tracer.add("limit", {"reason": "max_tool_calls"})
                    return   {"status": "limit", "text": "лимит вызовов инструментов"}
                name= tc["function"]["name"]
                tool_calls_count += 1
                tracer.add("tool_start", {"name": name})
                if name== "get_account":
                    result= tool_get_account(token)
                elif name== "get_service_status":
                    result= tool_get_service_status(token, "upload", "eu")
                elif name== "get_ticket":
                    result= tool_get_ticket(token, "T100")
                elif name== "search_knowledge":
                    result= tool_search_knowledge(token, user, "upload limit Team", top_k= top_k)
                else:
                    result= {"error": "unknown tool"}
                tracer.add("tool_end", {"name": name})
                messages.append({"role": "tool", "tool_call_id": tc["id"], "content": str(result)})
        else:
            tracer.add("done", {"step": step})
            return   {"status": "ok", "text": resp["content"]}
    tracer.add("limit", {"reason": "max_steps"})
    return   {"status": "limit", "text": "лимит шагов"}
