from fastapi import APIRouter, Depends
from app.core.permissions import get_current_profile, assert_facility_access, NETWORK_ADMIN
from app.services.analytics import facility_dashboard
from app.services.inventory import list_batches
from app.services.repository import Repository

router = APIRouter(prefix="/analytics", tags=["Analytics"])

@router.get("/facility")
def facility_analytics(facility_id: str, profile: dict = Depends(get_current_profile)):
    return facility_dashboard(profile, facility_id)

@router.get("/network")
def network_analytics(profile: dict = Depends(get_current_profile)):
    if profile["role"] not in {NETWORK_ADMIN, "demo_viewer"}:
        raise __import__("fastapi").HTTPException(status_code=403, detail="Network admin only")
    facilities = Repository("facilities").list()
    batches = Repository("inventory_batches").list()
    medicines = Repository("medicines").list()
    eligible_units = 0.0
    for facility in facilities:
        scoped_batches = list_batches(profile, str(facility["id"]))
        eligible_units += sum(
            float(batch.get("eligible_quantity") or 0)
            for batch in scoped_batches
        )
    summary = {
        "facility_count": len(facilities),
        "batch_count": len(batches),
        "total_available_units": eligible_units,
    }
    if profile["role"] == "demo_viewer":
        # Aggregate metrics only; no facility, staff, or supplier records are returned.
        medicine_count = len(Repository("medicines").list())
        summary.update({
            "total_facilities": summary["facility_count"],
            "total_batches": summary["batch_count"],
            "total_medicines": medicine_count,
        })
    return summary
