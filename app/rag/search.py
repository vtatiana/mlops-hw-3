from qdrant_client import QdrantClient
from qdrant_client.models import Filter, FieldCondition, MatchValue, MatchAny, IsNullCondition, PayloadField
from app.rag.embeddings import embed_query

QDRANT_HOST= "qdrant"
QDRANT_PORT= 6333
COLLECTION= "knowledge_chunks"

def get_client():
    return   QdrantClient(host=QDRANT_HOST, port=QDRANT_PORT)

def search(query, user, top_k= 5):
    client= get_client()
    qvec= embed_query(query)
    must= [
        FieldCondition(key= "status", match= MatchValue(value= "current")),
    ]
    if user["role"] == "operator":
        scopes= ["public", "tenant", "operator"]
    else:
        scopes= ["public", "tenant"]
    must.append(FieldCondition(key= "scope", match= MatchAny(any= scopes)))
    should= [
        FieldCondition(key= "tenant_id", match= MatchValue(value= user["tenant_id"])),
        IsNullCondition(is_null= PayloadField(key= "tenant_id")),
    ]
    flt= Filter(must= must, should= should)
    res= client.query_points(
        collection_name= COLLECTION,
        query= qvec,
        limit= top_k,
        query_filter= flt,
    )
    return   [
        {
            "document_id": r.payload["document_id"],
            "version": r.payload["version"],
            "chunk_id": r.payload["chunk_id"],
            "title": r.payload["title"],
            "text": r.payload["text"],
            "score": r.score,
            "scope": r.payload["scope"],
            "tenant_id": r.payload["tenant_id"],
        }
        for r in res.points
    ]
