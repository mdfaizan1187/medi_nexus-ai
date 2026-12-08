from fastapi import APIRouter, Depends
from app.core.permissions import get_current_profile, assert_facility_access, NETWORK_ADMIN
from app.services.analytics import facility_dashboard
from app.services.repository import Repository

router = APIRouter(prefix="/analytics", tags=["Analytics"])

@router.get("/facility")
def facility_analytics(facility_id: str, profile: dict = Depends(get_current_profile)):
    return facility_dashboard(profile, facility_id)

@router.get("/network")
def network_analytics(profile: dict = Depends(get_current_profile)):
    if profile["role"] != NETWORK_ADMIN:
        raise __import__("fastapi").HTTPException(status_code=403, detail="Network admin only")
    facilities = Repository("facilities").list()
    batches = Repository("inventory_batches").list()
    return {
        "facility_count": len(facilities),
        "batch_count": len(batches),
        "total_available_units": sum(int(b.get("quantity_available") or 0) for b in batches),
    }
