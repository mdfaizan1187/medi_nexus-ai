from fastapi import APIRouter, Depends
from app.core.permissions import get_current_profile, assert_facility_access
from app.services.repository import Repository
from app.engines.expiry import expiry_assessment

router = APIRouter(prefix="/expiry", tags=["Expiry Intelligence"])

@router.get("/assess")
def assess(facility_id: str, profile: dict = Depends(get_current_profile)):
    assert_facility_access(profile, facility_id)
    batches = Repository("inventory_batches").list({"facility_id": facility_id})
    return [expiry_assessment(b) for b in batches if b.get("expiry_date")]
