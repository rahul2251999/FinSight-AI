from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class DocumentSource(BaseModel):
    title: str
    section: Optional[str] = None
    uri: Optional[str] = None
    score: Optional[float] = Field(
        default=None, description="Retriever relevance score if available."
    )


class Insight(BaseModel):
    metric: str
    value: Any
    details: Optional[str] = None


class ChatRequest(BaseModel):
    question: str
    merchant_id: Optional[str] = None
    filters: Optional[Dict[str, Any]] = Field(
        default=None, description="Jurisdiction/payment filters for retrieval."
    )


class ChatResponse(BaseModel):
    answer_text: str
    risk_score: Optional[int] = None
    sources: List[DocumentSource] = Field(default_factory=list)
    insights: List[Insight] = Field(default_factory=list)


class RiskAnalyzeRequest(BaseModel):
    merchant_id: str
    lookback_days: int = Field(default=90, ge=1, le=365)
    question: Optional[str] = Field(
        default=None, description="Optional analyst question to pair with scoring."
    )


class RiskFactor(BaseModel):
    name: str
    weight: int
    rationale: str


class RiskAnalyzeResponse(BaseModel):
    merchant_id: str
    risk_score: int
    factors: List[RiskFactor]
    recommendations: List[str]
    sources: List[DocumentSource] = Field(default_factory=list)


class ReindexRequest(BaseModel):
    dataset: Optional[str] = Field(
        default=None,
        description="Regulations, internal_policies, playbooks, or all.",
    )


class ReindexResponse(BaseModel):
    status: str
    details: Optional[str] = None
