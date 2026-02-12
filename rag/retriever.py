from rag.qdrant_client import get_client
from rag.memory_schema import MemoryType

client = get_client()

def retrieve_memory(
    query: str,
    memory_type: MemoryType,
    limit: int = 5
):
    results = client.query(
        collection_name=memory_type.value,
        query_text=query,
        limit=limit
    )

    memories = []
    for point in results:
        if point.payload and "content" in point.payload:
            memories.append(point.payload["content"])

    return memories
