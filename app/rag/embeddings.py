from sentence_transformers import SentenceTransformer

MODEL_NAME= "all-MiniLM-L6-v2"
_model= None

def get_model():
    global _model
    if _model is None:
        _model= SentenceTransformer(MODEL_NAME)
    return   _model

def embed_texts(texts):
    model= get_model()
    return   model.encode(texts, normalize_embeddings=True).tolist()

def embed_query(text):
    model= get_model()
    return   model.encode([text], normalize_embeddings=True)[0].tolist()
