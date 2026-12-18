from app.llm.fake_client import fake_chat_with_retry

def main():
    r1= fake_chat_with_retry([{"role": "user", "content": "привет"}], mode= "text", fail_mode= "429")
    print("after retry:", r1)
    try:
        r2= fake_chat_with_retry([{"role": "user", "content": "привет"}], mode= "text", fail_mode= "429", max_retries= 2)
        print("unexpected success:", r2)
    except Exception as e:
        print("failed as expected:", e)

if __name__== "__main__":
    main()
