from typing import List, Tuple

from app.data.dynamo import compute_aggregates, get_merchant, get_recent_transactions
from app.models.schemas import Insight


def score_risk(merchant_id: str | None, lookback_days: int = 90) -> Tuple[int, List[Insight]]:
    base_score = 50
    insights: List[Insight] = []

    if not merchant_id:
        return base_score, insights

    merchant = get_merchant(merchant_id)
    transactions = get_recent_transactions(merchant_id, lookback_days=lookback_days)
    chargeback_rate, anomalies = compute_aggregates(transactions)

    # Rules-based scoring
    if chargeback_rate > 0.015:
        base_score += 20
        insights.append(
            Insight(
                metric="chargeback_rate",
                value=f"{chargeback_rate*100:.2f}%",
                details="Higher than 1.5% threshold",
            )
        )

    if anomalies > 3:
        base_score += 10
        insights.append(
            Insight(metric="anomaly_count", value=anomalies, details="More than 3 anomalies last period")
        )

    if merchant and merchant.get("country") in {"NG", "TR", "RU"}:
        base_score += 10
        insights.append(
            Insight(
                metric="high_risk_country",
                value=merchant.get("country"),
                details="Merchant located in higher risk jurisdiction",
            )
        )
    elif merchant:
        base_score -= 5
        insights.append(
            Insight(metric="stable_country", value=merchant.get("country"), details="No high-risk country flags")
        )

    base_score = max(0, min(100, base_score))
    return base_score, insights
