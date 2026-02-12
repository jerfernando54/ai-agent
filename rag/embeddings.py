from sentence_transformers import SentenceTransformer

_model = SentenceTransformer("all-MiniLM-L6-v2")

def embed_text(text: str) -> list[float]:
    return _model.encode(text).tolist()

def get_vector_size() -> int:
    return _model.get_sentence_embedding_dimension()
