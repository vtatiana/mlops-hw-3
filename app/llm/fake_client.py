import time

def fake_chat(messages, mode= "text", fail_mode= None):
    #  имитация сбоев для тестов
    if fail_mode == "429":
        raise Exception("429 rate limit")
    if fail_mode == "5xx":
        raise Exception("503 service unavailable")
    if fail_mode == "timeout":
        raise Exception("timeout")
    if mode== "tool_account":
        return   {
            "role": "assistant",
            "content": None,
            "tool_calls": [
                {
                    "id": "call_1",
                    "type": "function",
                    "function": {"name": "get_account", "arguments": "{}"},
                }
            ],
        }
    if mode== "tool_search":
        return   {
            "role": "assistant",
            "content": None,
            "tool_calls": [
                {
                    "id": "call_1",
                    "type": "function",
                    "function": {"name": "search_knowledge", "arguments": '{"query": "upload limit Team"}'},
                }
            ],
        }
    return   {"role": "assistant", "content": "Это тестовый ответ имитатора."}

def fake_chat_with_retry(messages, mode= "text", fail_mode= None, max_retries= 3, timeout_sec= 30):
    start= time.time()
    last_err= None
    for attempt in range(max_retries):
        if time.time() -start > timeout_sec:
            raise Exception("total timeout exceeded")
        try:
            return   fake_chat(messages, mode= mode, fail_mode= fail_mode if attempt == 0 else None)
        except Exception as e:
            last_err= e
            time.sleep(0.1)
    raise last_err
