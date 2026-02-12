import uuid
from rag.qdrant_client import get_client
from rag.embeddings import embed_text
from rag.memory_schema import MemoryType

def save_memory(
    text: str,
    memory_type: MemoryType,
    metadata: dict | None = None
):
    client = get_client()
    vector = embed_text(text)

    client.upsert(
        collection_name=memory_type.value,
        points=[
            {
                "id": str(uuid.uuid4()),
                "vector": vector,
                "payload": {
                    "text": text,
                    **(metadata or {})
                }
            }
        ]
    )
