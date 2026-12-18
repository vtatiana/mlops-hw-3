from app.llm.fake_client import fake_chat

def main():
    r1= fake_chat([{"role": "user", "content": "привет"}], mode= "text")
    print("text:", r1["content"])
    r2= fake_chat([{"role": "user", "content": "какой тариф?"}], mode= "tool_account")
    print("tool:", r2["tool_calls"][0]["function"]["name"])

if __name__== "__main__":
    main()
