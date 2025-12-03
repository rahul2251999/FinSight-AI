# FinSight AI

FinSight AI is a fintech RAG + risk analysis platform that blends regulatory knowledge with transactional context. This repo contains a runnable FastAPI app, mock-friendly RAG/risk logic, ingestion scaffolding, Terraform starters, CI workflow, and Dockerfile so you can build and demo an AWS deployment quickly.

## High-level architecture
- **UI**: React (or start with Swagger) served via CloudFront + S3.
- **API / RAG services (ECS Fargate)**: FastAPI (`api-service`, `rag-service`), Cognito-authenticated.
- **Search**: OpenSearch Serverless with vector + BM25 indices for regulations, internal policies, and playbooks.
- **Storage**: S3 for raw/processed docs and model artifacts; DynamoDB for merchants, transactions, documents, feedback, and risk events.
- **Model**: LLaMA fine-tuned with QLoRA on SageMaker; real-time inference endpoints (stage/prod) plus embedding endpoint.
- **Security**: Cognito (JWT), IAM roles per task, KMS for S3/DynamoDB/OpenSearch, VPC endpoints.
- **Observability**: CloudWatch logs/metrics/alarms, X-Ray tracing, CloudTrail audit.
- **CI/CD**: CodePipeline + CodeBuild → ECR → ECS deploy; infra via Terraform/CDK.

Text diagram
```
[Analyst Browser/React] -- Cognito JWT -->
[FastAPI API on ECS] --> [RAG Orchestrator on ECS]
      |                    |            \
      |                    |             -> [SageMaker Endpoint (LLaMA)]
      |                    -> [OpenSearch] (vector + BM25, docs w/ metadata)
      |                    -> [DynamoDB] (merchants/txns/risk_events)
      |                    -> [S3] (raw/processed docs, artifacts)
      -> [CloudWatch/X-Ray/CloudTrail]
```

## Data model (operational)
- **DynamoDB tables** (Terraform starters included for merchants/transactions/risk_events):
  - `merchant_id` PK, attributes: name, mcc, country, onboarding_date.
  - `transactions`: PK `merchant_id`, SK `txn_date`; attributes: amount, currency, country, chargeback, anomaly flags.
  - `risk_events`: PK `event_id`; attributes: merchant_id, score, factors, timestamp.
- **OpenSearch indices**:
  - `regulations`, `internal_policies`, `risk_playbooks` with fields: `text`, `title`, `section`, `uri`, `metadata.*`, vector embeddings.
- **S3 buckets**:
  - Raw docs (PDFs/policies), processed chunks, model artifacts.

## Flows
- **Ingestion/indexing**
  1) New doc lands in S3 bucket.
  2) Event triggers Lambda/ECS ingestion task.
  3) Download → extract text → chunk → embed (SageMaker embedding endpoint) → bulk index to OpenSearch with metadata.
  4) Update doc status/catalog in DynamoDB.
- **Query/RAG**
  1) `POST /api/chat` with question + merchant_id + filters.
  2) Auth via Cognito JWT; log request metadata.
  3) Retrieve top chunks across indices with filters (jurisdiction, payment type).
  4) Fetch merchant + recent txn aggregates from DynamoDB.
  5) Build prompt and call SageMaker LLaMA endpoint.
  6) Post-process answer with citations + rule-based risk score; return JSON.
- **Risk scoring**
  - Rules-first engine uses chargeback rate, anomalies, high-risk geos, good history credits; returns score 0–100 with factors and recommendations.
- **Feedback/training loop**
  - Store feedback in DynamoDB/S3; periodic SageMaker Processing builds datasets.
  - QLoRA fine-tune LLaMA; stage endpoint → eval → promote via weighted/blue-green.
- **CI/CD**
  - CodePipeline: Source → CodeBuild (tests, Docker build, push to ECR) → ECS deploy → smoke tests; optional infra stage for Terraform/CDK.

## Repo layout
- `app/main.py` – FastAPI entrypoint with `/health`.
- `app/api/routes_chat.py` – `POST /api/chat` RAG endpoint.
- `app/api/routes_risk.py` – `POST /api/risk/analyze` risk scoring endpoint.
- `app/api/routes_admin.py` – `POST /api/admin/reindex` ingestion trigger.
- `app/rag/` – prompt builder, OpenSearch retriever (local stub + client), SageMaker client interface, rule-based risk engine, orchestrator.
- `app/ingestion/` – chunker, embedder (local stub or SageMaker embedding), S3 listener/downloader, OpenSearch bulk indexer.
- `app/data/` – DynamoDB access helpers with mock data for local/dev.
- `app/core/` – config, logging, security (Cognito JWT verification scaffold), AWS clients.
- `app/models/schemas.py` – Pydantic models for requests/responses.
- `infra/terraform/` – starters for S3 + DynamoDB (extend for ECS/OpenSearch/Cognito/SageMaker/KMS/CodePipeline).
- `tests/` – unit tests for risk engine, chat flow, retriever stub.
- `.github/workflows/ci.yml` – GitHub Actions to install deps and run pytest.
- `Dockerfile` – production image for ECS.
- `.env.example` – environment template.

## Configuration
Copy `.env.example` to `.env` and set:
- `ENV=local|prod`
- `AWS_REGION`
- `OPENSEARCH_ENDPOINT`, `OPENSEARCH_INDEX_*`
- `SAGEMAKER_ENDPOINT_NAME`, `SAGEMAKER_EMBEDDING_ENDPOINT`
- `COGNITO_JWKS_URL`, `COGNITO_AUDIENCE`
- `DYNAMO_TABLE_*`
- `S3_DOCS_BUCKET`
- `ENABLE_MOCK_DATA` (set False in prod)

## Running locally
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```
Open `http://localhost:8000/docs` for Swagger.

Run tests:
```bash
pytest
```

## Deploying to AWS (high level)
1) Build and push image:
```bash
docker build -t finsight-ai .
# tag and push to ECR (aws ecr get-login-password ...; docker push ...)
```
2) Infra (extend Terraform first):
```bash
cd infra/terraform
terraform init
terraform apply -var="project=finsight" -var="region=us-east-1"
```
3) Create/OpenSearch collections, Cognito user pool/app client, SageMaker endpoints (model + embedding), ECS Fargate services for API/RAG, attach IAM roles with least privilege.
4) Set task/env vars from `.env`, wire security groups/VPC endpoints, and add CloudWatch log groups/alarms.
5) Optionally stand up CodePipeline/CodeBuild for CI/CD.

## Security and ops
- Cognito JWT validation (scaffolded), per-route auth; add RBAC as needed.
- KMS encryption for S3/DynamoDB/OpenSearch; IAM roles per ECS task/Lambda/SageMaker.
- CloudWatch metrics/alarms for p95 latency, 5xx, SageMaker errors; X-Ray traces; CloudTrail audit.

## What’s ready vs. to finish
- Ready: FastAPI routes, RAG/risk orchestration with mocks, ingestion scaffolding, AWS client hooks, Dockerfile, Terraform starters (S3/DynamoDB), CI workflow, tests.
- To finish for prod: wire real OpenSearch/SageMaker/DynamoDB/S3/Cognito endpoints; implement vector + metadata retrieval; replace mocks; complete ingestion triggers; extend Terraform for ECS/OpenSearch/Cognito/KMS/CodePipeline; harden auth/RBAC; expand tests and monitoring.
