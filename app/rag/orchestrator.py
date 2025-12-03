from typing import List

from app.core.config import get_settings
from app.models.schemas import (
    ChatRequest,
    ChatResponse,
    DocumentSource,
    Insight,
    RiskAnalyzeRequest,
    RiskAnalyzeResponse,
    RiskFactor,
)
from app.rag.prompt_builder import build_prompt
from app.rag.retriever_opensearch import retrieve_context
from app.rag.risk_engine import score_risk
from app.rag.sagemaker_client import call_model


def generate_chat_response(payload: ChatRequest) -> ChatResponse:
    settings = get_settings()
    sources: List[DocumentSource] = []
    sources.extend(
        retrieve_context(
            payload.question,
            payload.filters,
            index=settings.opensearch_index_regulations,
        )
    )
    sources.extend(
        retrieve_context(
            payload.question,
            payload.filters,
            index=settings.opensearch_index_internal,
        )
    )
    prompt = build_prompt(question=payload.question, sources=sources)
    model_answer = call_model(prompt)
    risk_score, insights = score_risk(
        merchant_id=payload.merchant_id, lookback_days=payload.filters.get("lookback_days", 90) if payload.filters else 90
    )

    return ChatResponse(
        answer_text=model_answer,
        risk_score=risk_score,
        sources=sources,
        insights=insights,
    )


def analyze_risk(payload: RiskAnalyzeRequest) -> RiskAnalyzeResponse:
    risk_score, insights = score_risk(
        merchant_id=payload.merchant_id, lookback_days=payload.lookback_days
    )
    factors: List[RiskFactor] = [
        RiskFactor(name=i.metric, weight=10, rationale=i.details or "")
        for i in insights
    ]

    return RiskAnalyzeResponse(
        merchant_id=payload.merchant_id,
        risk_score=risk_score,
        factors=factors,
        recommendations=[
            "Monitor cross-border traffic weekly.",
            "Tighten KYC checks for high-risk geographies.",
        ],
        sources=retrieve_context(payload.question or "risk analysis", None),
    )
