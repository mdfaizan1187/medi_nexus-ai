from app.core.permissions import assert_facility_access
from app.services.inventory import list_batches


def facility_dashboard(profile: dict, facility_id: str) -> dict:
    """Return facility metrics based on expiry- and reservation-aware stock."""
    assert_facility_access(profile, facility_id)
    batches = list_batches(profile, facility_id)
    eligible_batches = [
        batch for batch in batches
        if batch.get("is_eligible")
    ]
    return {
        "facility_id": facility_id,
        "batch_count": len(batches),
        "active_batch_count": len(eligible_batches),
        "total_available_units": sum(
            float(batch.get("eligible_quantity") or 0)
            for batch in batches
        ),
    }
