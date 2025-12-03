from typing import Dict, List, Optional, Tuple

from opensearchpy import OpenSearch, RequestsHttpConnection, helpers

from app.core.config import get_settings
from app.models.schemas import DocumentSource

_client: Optional[OpenSearch] = None


def _get_client() -> Optional[OpenSearch]:
    global _client
    settings = get_settings()
    if settings.env == "local":
        return None
    if _client:
        return _client
    host = settings.opensearch_endpoint
    if not host.startswith("https://"):
        host = f"https://{host}"
    _client = OpenSearch(
        hosts=[host],
        http_compress=True,
        use_ssl=True,
        verify_certs=True,
        connection_class=RequestsHttpConnection,
    )
    return _client


def _build_filters(filters: Optional[Dict]) -> List[Dict]:
    if not filters:
        return []
    return [{"term": {f"metadata.{k}": v}} for k, v in filters.items()]


def retrieve_context(
    question: str, filters: Optional[Dict] = None, index: str = "regulations"
) -> List[DocumentSource]:
    client = _get_client()
    if client is None:
        # Local stub results
        return [
            DocumentSource(
                title="PCI DSS section 3.2",
                section="Data protection",
                uri="s3://finsightai-regulations/pci.pdf#3.2",
                score=0.82,
            ),
            DocumentSource(
                title="Internal AML Playbook",
                section="Cross-border transactions",
                uri="s3://finsightai-internal/aml_playbook.pdf#5",
                score=0.77,
            ),
        ]

    body = {
        "size": 5,
        "query": {
            "bool": {
                "must": [
                    {
                        "multi_match": {
                            "query": question,
                            "fields": ["text^2", "title", "section"],
                        }
                    }
                ],
                "filter": _build_filters(filters),
            }
        },
    }

    resp = client.search(index=index, body=body)
    hits = resp.get("hits", {}).get("hits", [])
    return [
        DocumentSource(
            title=hit["_source"].get("title", ""),
            section=hit["_source"].get("section"),
            uri=hit["_source"].get("uri"),
            score=hit.get("_score"),
        )
        for hit in hits
    ]


def bulk_index(
    index: str, docs: List[Tuple[str, str, Dict]]
) -> None:
    client = _get_client()
    if client is None:
        return
    actions = []
    for doc_id, text, metadata in docs:
        actions.append(
            {
                "_op_type": "index",
                "_index": index,
                "_id": doc_id,
                "_source": {"text": text, "metadata": metadata, "title": metadata.get("title", "")},
            }
        )
    helpers.bulk(client, actions)
