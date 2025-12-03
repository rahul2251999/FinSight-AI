import os
from functools import lru_cache

from pydantic import BaseSettings


class Settings(BaseSettings):
    env: str = os.getenv("ENV", "local")
    opensearch_endpoint: str = "https://opensearch-serverless"
    opensearch_index_regulations: str = "regulations"
    opensearch_index_internal: str = "internal_policies"
    opensearch_index_playbooks: str = "risk_playbooks"
    sagemaker_endpoint_name: str = "finsight-llama"
    sagemaker_embedding_endpoint: str = "finsight-embedder"
    aws_region: str = os.getenv("AWS_REGION", "us-east-1")
    cognito_jwks_url: str = ""
    cognito_audience: str = ""
    dynamo_table_merchants: str = "finsight-merchants"
    dynamo_table_transactions: str = "finsight-transactions"
    dynamo_table_risk_events: str = "finsight-risk-events"
    s3_docs_bucket: str = "finsightai-regulations"
    enable_mock_data: bool = True

    class Config:
        env_file = ".env"


@lru_cache()
def get_settings() -> Settings:
    return Settings()
