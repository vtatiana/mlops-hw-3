from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
from app.rag.embeddings import embed_texts, embed_query
from app.memory.store import get_active_fact_ids

QDRANT_HOST= "qdrant"
QDRANT_PORT= 6333
MEM_COLLECTION= "user_memory"
VECTOR_SIZE= 384

def get_client():
    return   QdrantClient(host=QDRANT_HOST, port=QDRANT_PORT)

def ensure_collection(client):
    if not client.collection_exists(MEM_COLLECTION):
        client.create_collection(
            collection_name= MEM_COLLECTION,
            vectors_config= VectorParams(size= VECTOR_SIZE, distance= Distance.COSINE),
        )

def index_fact(fact_id, user_id, fact):
    client= get_client()
    ensure_collection(client)
    vec= embed_texts([fact])[0]
    client.upsert(
        collection_name= MEM_COLLECTION,
        points= [
            PointStruct(
                id= fact_id,
                vector= vec,
                payload= {"user_id": user_id, "fact": fact},
            )
        ],
    )

def search_memory(user_id, query, top_k= 5):
    client= get_client()
    ensure_collection(client)
    qvec= embed_query(query)
    res= client.query_points(
        collection_name= MEM_COLLECTION,
        query= qvec,
        limit= top_k,
    )
    active= get_active_fact_ids(user_id)
    return   [
        {"id": r.id, "fact": r.payload["fact"], "score": r.score}
        for r in res.points
        if r.payload.get("user_id") == user_id and r.id in active
    ]

def reindex_memory(user_id):
    from app.memory.store import get_facts
    facts= get_facts(user_id)
    for fid, fact, _ in facts:
        index_fact(fid, user_id, fact)
    return   len(facts)
