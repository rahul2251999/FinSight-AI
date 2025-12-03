import json
from typing import List

from app.core.aws import get_sagemaker_runtime
from app.core.config import get_settings


def embed_chunks(chunks: List[str]) -> List[List[float]]:
    settings = get_settings()
    if settings.env == "local":
        # Deterministic dummy vectors for local/dev
        return [[float(idx % 5) for _ in range(10)] for idx, _ in enumerate(chunks)]

    sm = get_sagemaker_runtime()
    body = json.dumps({"inputs": chunks})
    resp = sm.invoke_endpoint(
        EndpointName=settings.sagemaker_embedding_endpoint,
        ContentType="application/json",
        Body=body,
    )
    payload = resp["Body"].read().decode("utf-8")
    try:
        parsed = json.loads(payload)
        if isinstance(parsed, list):
            return parsed
        if isinstance(parsed, dict) and "embeddings" in parsed:
            return parsed["embeddings"]
    except json.JSONDecodeError:
        pass
    return [[0.0 for _ in range(10)] for _ in chunks]
