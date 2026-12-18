from app.rag.search import search

def tool_search_knowledge(token, user, query, top_k= 5):
    return   search(query, user, top_k= top_k)
