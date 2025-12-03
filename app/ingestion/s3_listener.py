from typing import Dict, List

from app.core.aws import get_s3_client
from app.core.config import get_settings
from app.ingestion.doc_chunker import chunk_text, extract_text_from_pdf
from app.ingestion.embedder import embed_chunks
from app.ingestion.indexer_opensearch import index_chunks


def handle_s3_event(event: Dict) -> List[str]:
    """Handle S3 event payload (Lambda/ECS)."""
    results = []
    for record in event.get("Records", []):
        bucket = record["s3"]["bucket"]["name"]
        key = record["s3"]["object"]["key"]
        file_bytes = _download_file(bucket, key)
        process_document(file_bytes, metadata={"source_bucket": bucket, "key": key})
        results.append(f"Processed {bucket}/{key}")
    return results


def _download_file(bucket: str, key: str) -> bytes:
    settings = get_settings()
    if settings.env == "local":
        return b"Sample text for local ingestion"
    s3 = get_s3_client()
    obj = s3.get_object(Bucket=bucket, Key=key)
    return obj["Body"].read()


def process_document(file_bytes: bytes, metadata: Dict) -> str:
    doc_id, text = extract_text_from_pdf(file_bytes)
    chunks = chunk_text(text)
    vectors = embed_chunks(chunks)
    index_chunks(doc_id=doc_id, chunks=chunks, vectors=vectors, metadata=metadata)
    return doc_id
