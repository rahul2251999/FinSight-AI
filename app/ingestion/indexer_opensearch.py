from typing import Dict, List, Optional

from app.core.config import get_settings
from app.rag.retriever_opensearch import bulk_index


def trigger_reindex(dataset: str | None = None) -> str:
    # TODO: kick off ECS ingestion task or Lambda via EventBridge
    target = dataset or "all"
    return f"Reindex initiated for {target} datasets."


def index_chunks(
    doc_id: str, chunks: List[str], vectors: List[List[float]], metadata: Optional[Dict] = None
) -> None:
    settings = get_settings()
    if settings.env == "local":
        return
    metadata = metadata or {}
    docs = []
    for idx, chunk in enumerate(chunks):
        chunk_id = f"{doc_id}#{idx}"
        doc_meta = metadata | {"chunk": idx}
        docs.append((chunk_id, chunk, doc_meta))
    bulk_index(index=settings.opensearch_index_regulations, docs=docs)
