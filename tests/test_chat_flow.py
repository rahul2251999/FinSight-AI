from app.models.schemas import ChatRequest
from app.rag.orchestrator import generate_chat_response


def test_chat_response_returns_sources_and_answer():
    payload = ChatRequest(question="Why is merchant risky?", merchant_id="m_abc")
    response = generate_chat_response(payload)
    assert response.answer_text
    assert response.sources
    assert isinstance(response.risk_score, int)
    assert response.risk_score >= 0
