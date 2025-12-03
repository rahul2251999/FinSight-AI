from app.rag.risk_engine import score_risk


def test_risk_engine_with_mock_data(monkeypatch):
    score, insights = score_risk("m_abc", lookback_days=90)
    assert isinstance(score, int)
    assert 0 <= score <= 100
    assert insights, "should return at least one insight with mock data"
