from qdrant_client import QdrantClient
from qdrant_client.models import VectorParams, Distance
from rag.memory_schema import MemoryType

client = QdrantClient(
    url="http://localhost:6333"
)

def init_collections(vector_size: int):
    existing = {c.name for c in client.get_collections().collections}

    for memory in MemoryType:
        if memory.value not in existing:
            client.create_collection(
                collection_name=memory.value,
                vectors_config=VectorParams(
                    size=vector_size,
                    distance=Distance.COSINE
                )
            )
def get_client() -> QdrantClient:
    return client