from app.llm.client import chat_once

def main():
    ans= chat_once([
        {"role": "user", "content": "Ответь одним словом: работает?"}
    ])
    print(ans)

if __name__== "__main__":
    main()
