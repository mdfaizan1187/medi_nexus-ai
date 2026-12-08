from datetime import date
from typing import Iterable

def classify_expiry(expiry_date: date, today: date | None = None) -> str:
    today = today or date.today()
    days = (expiry_date - today).days
    if days < 0:
        return "expired"
    if days <= 30:
        return "critical"
    if days <= 90:
        return "high"
    if days <= 180:
        return "medium"
    return "low"

def expiry_assessment(batch: dict, expected_daily_demand: float = 0.0, today: date | None = None) -> dict:
    expiry = batch["expiry_date"]
    if isinstance(expiry, str):
        expiry = date.fromisoformat(expiry)
    today = today or date.today()
    days_left = (expiry - today).days
    qty = int(batch.get("quantity_available") or 0)
    demand_before_expiry = max(0.0, expected_daily_demand) * max(0, days_left)
    expected_wastage = max(0, qty - int(demand_before_expiry))
    return {
        "batch_id": batch.get("id"),
        "days_to_expiry": days_left,
        "risk_level": classify_expiry(expiry, today),
        "expected_wastage_quantity": expected_wastage,
        "explanation": "Estimated from available batch quantity and expected demand before expiry.",
    }

def fefo_sort(batches: Iterable[dict]) -> list[dict]:
    return sorted(batches, key=lambda b: str(b.get("expiry_date", "9999-12-31")))
