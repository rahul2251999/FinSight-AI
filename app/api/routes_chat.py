from fastapi import APIRouter, Depends

from app.core.security import get_current_user
from app.models.schemas import ChatRequest, ChatResponse
from app.rag.orchestrator import generate_chat_response
from fastapi import HTTPException

router = APIRouter(tags=["chat"])


@router.post("/chat", response_model=ChatResponse)
def chat(payload: ChatRequest, user: str = Depends(get_current_user)) -> ChatResponse:
    _ = user  # placeholder until Cognito verification is wired
    try:
        return generate_chat_response(payload)
    except Exception as exc:  # pragma: no cover - defensive catch
        raise HTTPException(status_code=500, detail=str(exc))
