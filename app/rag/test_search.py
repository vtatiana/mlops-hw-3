from app.rag.search import search

def main():
    user= {"user_id": "alice", "tenant_id": "aurora", "role": "user"}
    q= "Можно загрузить файл 800 МиБ на Team?"
    res= search(q, user, top_k= 5)
    for r in res:
        print(f"{r['document_id']} v{r['version']} score={r['score']:.3f} scope={r['scope']}")
        print(r["text"][:120])
        print()

if __name__== "__main__":
    main()
