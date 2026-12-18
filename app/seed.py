from app.rag.indexer import load_documents, index_documents

def main():
    docs= load_documents()
    count= index_documents(docs)
    print(f"проиндексировано чанков: {count}")

if __name__== "__main__":
    main()
