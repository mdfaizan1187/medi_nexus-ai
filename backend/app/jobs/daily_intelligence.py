"""Callable scheduled job entry points. Configure an external scheduler/worker to invoke these."""
from app.services.repository import Repository
from app.engines.expiry import expiry_assessment

def evaluate_expiry_alerts() -> int:
    batches = Repository("inventory_batches").list()
    count = 0
    for batch in batches:
        if not batch.get("expiry_date"):
            continue
        assessment = expiry_assessment(batch)
        if assessment["risk_level"] in {"critical", "high", "expired"}:
            Repository("expiry_alerts").insert({
                "batch_id": assessment["batch_id"],
                "risk_level": assessment["risk_level"],
                "expected_wastage_quantity": assessment["expected_wastage_quantity"],
                "explanation": assessment["explanation"],
                "status": "open",
            })
            count += 1
    return count
