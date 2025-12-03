from fastapi import APIRouter, Depends

from app.core.security import get_current_user
from app.ingestion.indexer_opensearch import trigger_reindex
from app.models.schemas import ReindexRequest, ReindexResponse

router = APIRouter(tags=["admin"])


@router.post("/reindex", response_model=ReindexResponse)
def reindex(
    payload: ReindexRequest, user: str = Depends(get_current_user)
) -> ReindexResponse:
    _ = user
    status = trigger_reindex(payload.dataset)
    return ReindexResponse(status="started", details=status)
