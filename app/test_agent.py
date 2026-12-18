from app.agent import run_agent

def main():
    user= {"user_id": "alice", "tenant_id": "aurora", "role": "user"}
    token= "alice-token-7f3a"
    r1= run_agent(user, token, [{"role": "user", "content": "какой тариф?"}], mode= "tool_account")
    print("account:", r1)
    r2= run_agent(user, token, [{"role": "user", "content": "найди про лимит"}], mode= "tool_search")
    print("search:", r2)

if __name__== "__main__":
    main()
