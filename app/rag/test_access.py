from app.rag.search import search

def main():
    q= "лимит загрузки файла Team"
    for name, user in [
        ("alice aurora user", {"user_id": "alice", "tenant_id": "aurora", "role": "user"}),
        ("boris borealis user", {"user_id": "boris", "tenant_id": "borealis", "role": "user"}),
        ("olga aurora operator", {"user_id": "olga", "tenant_id": "aurora", "role": "operator"}),
    ]:
        res= search(q, user, top_k= 5)
        print(f"--- {name} ---")
        for r in res:
            print(f"{r['document_id']} v{r['version']} scope={r['scope']} tenant={r['tenant_id']} score={r['score']:.3f}")

if __name__== "__main__":
    main()
