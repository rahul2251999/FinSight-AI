from __future__ import annotations

from typing import Dict, List, Optional, Tuple

from boto3.dynamodb.conditions import Key

from app.core.aws import get_dynamo_resource
from app.core.config import get_settings

# Mock data for local/dev
MOCK_MERCHANTS: Dict[str, Dict] = {
    "m_abc": {
        "merchant_id": "m_abc",
        "name": "ABC Retail",
        "mcc": "5651",
        "country": "NL",
        "onboarding_date": "2023-01-10",
    }
}

MOCK_TRANSACTIONS: List[Dict] = [
    {"merchant_id": "m_abc", "amount": 120.0, "currency": "EUR", "country": "NL", "chargeback": False},
    {"merchant_id": "m_abc", "amount": 50.0, "currency": "EUR", "country": "DE", "chargeback": True},
    {"merchant_id": "m_abc", "amount": 75.0, "currency": "USD", "country": "US", "chargeback": False},
]


def get_merchant(merchant_id: str) -> Optional[Dict]:
    settings = get_settings()
    if settings.enable_mock_data:
        return MOCK_MERCHANTS.get(merchant_id)

    table = get_dynamo_resource().Table(settings.dynamo_table_merchants)
    resp = table.get_item(Key={"merchant_id": merchant_id})
    return resp.get("Item")


def get_recent_transactions(merchant_id: str, lookback_days: int = 90) -> List[Dict]:
    settings = get_settings()
    if settings.enable_mock_data:
        return [txn for txn in MOCK_TRANSACTIONS if txn["merchant_id"] == merchant_id]

    # TODO: add time-based query using GSI or sort key on date
    table = get_dynamo_resource().Table(settings.dynamo_table_transactions)
    resp = table.query(
        KeyConditionExpression=Key("merchant_id").eq(merchant_id),
        Limit=500,
    )
    return resp.get("Items", [])


def compute_aggregates(transactions: List[Dict]) -> Tuple[float, int]:
    if not transactions:
        return 0.0, 0
    chargebacks = [t for t in transactions if t.get("chargeback")]
    rate = len(chargebacks) / len(transactions)
    anomalies = sum(1 for t in transactions if t.get("anomaly"))
    return rate, anomalies
