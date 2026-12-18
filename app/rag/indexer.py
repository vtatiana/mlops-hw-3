import json
import uuid
from pathlib import Path
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
from app.rag.embeddings import embed_texts
from app.rag.chunking import chunk_text

QDRANT_HOST= "qdrant"
QDRANT_PORT= 6333
COLLECTION= "knowledge_chunks"
VECTOR_SIZE= 384

def get_client():
    return   QdrantClient(host=QDRANT_HOST, port=QDRANT_PORT)

def ensure_collection(client):
    if not client.collection_exists(COLLECTION):
        client.create_collection(
            collection_name= COLLECTION,
            vectors_config= VectorParams(size= VECTOR_SIZE, distance= Distance.COSINE),
        )

def load_documents(path= "/app/data/knowledge.jsonl"):
    docs= []
    with open(path, encoding= "utf-8") as f:
        for line in f:
            if line.strip():
                docs.append(json.loads(line))
    return   docs

def index_documents(docs):
    client= get_client()
    ensure_collection(client)
    existing= set()
    offset= None
    while True:
        points, offset= client.scroll(
            collection_name= COLLECTION,
            limit= 100,
            offset= offset,
            with_payload= True,
        )
        for p in points:
            existing.add((p.payload["document_id"], p.payload["version"], p.payload["chunk_id"]))
        if offset is None:
            break
    points= []
    for doc in docs:
        chunks= chunk_text(doc["text"])
        vecs= embed_texts(chunks)
        for i, (ch, vec) in enumerate(zip(chunks, vecs)):
            key= (doc["document_id"], doc["version"], i)
            if key in existing:
                continue
            points.append(
                PointStruct(
                    id= str(uuid.uuid4()),
                    vector= vec,
                    payload= {
                        "document_id": doc["document_id"],
                        "version": doc["version"],
                        "chunk_id": i,
                        "scope": doc["scope"],
                        "tenant_id": doc["tenant_id"],
                        "status": doc["status"],
                        "title": doc["title"],
                        "text": ch,
                    },
                )
            )
    if points:
        client.upsert(collection_name= COLLECTION, points= points)
    return   len(points)
