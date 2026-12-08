from app.services.repository import Repository
from app.core.permissions import assert_facility_access

def facility_dashboard(profile: dict, facility_id: str) -> dict:
    assert_facility_access(profile, facility_id)
    batches = Repository("inventory_batches").list({"facility_id": facility_id})
    active_batches = [b for b in batches if b.get("status") == "active"]
    return {
        "facility_id": facility_id,
        "batch_count": len(batches),
        "active_batch_count": len(active_batches),
        "total_available_units": sum(int(b.get("quantity_available") or 0) for b in active_batches),
    }
