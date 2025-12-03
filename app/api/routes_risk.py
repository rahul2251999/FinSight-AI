from fastapi import APIRouter, Depends
from fastapi import HTTPException

from app.core.security import get_current_user
from app.models.schemas import RiskAnalyzeRequest, RiskAnalyzeResponse
from app.rag.orchestrator import analyze_risk

router = APIRouter(tags=["risk"])


@router.post("/risk/analyze", response_model=RiskAnalyzeResponse)
def risk_analyze(
    payload: RiskAnalyzeRequest, user: str = Depends(get_current_user)
) -> RiskAnalyzeResponse:
    _ = user
    try:
        return analyze_risk(payload)
    except Exception as exc:  # pragma: no cover - defensive catch
        raise HTTPException(status_code=500, detail=str(exc))
