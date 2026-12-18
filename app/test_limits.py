from app.agent import run_agent

def main():
    user= {"user_id": "alice", "tenant_id": "aurora", "role": "user"}
    token= "alice-token-7f3a"
    msgs= [{"role": "user", "content": "много инструментов"}]
    r= run_agent(user, token, msgs, mode= "tool_search")
    print("result:", r)
    print("tool_calls_count in msgs:", sum(1 for m in msgs if m.get("role") == "tool"))

if __name__== "__main__":
    main()
