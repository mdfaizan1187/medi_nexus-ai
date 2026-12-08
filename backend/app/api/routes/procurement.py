from fastapi import APIRouter, Depends
from app.core.permissions import get_current_profile, assert_facility_access
from app.services.repository import Repository
from app.engines.procurement import calculate_procurement

router = APIRouter(prefix="/procurement", tags=["Procurement Intelligence"])

@router.get("/recommendation")
def recommendation(facility_id: str, medicine_id: str, lead_days: int = 7,
                   profile: dict = Depends(get_current_profile)):
    assert_facility_access(profile, facility_id)
    batches = Repository("inventory_batches").list({"facility_id": facility_id, "medicine_id": medicine_id})
    on_hand = sum(int(b.get("quantity_available") or 0) for b in batches if b.get("status") == "active")
    consumption = Repository("daily_consumption").list({"facility_id": facility_id, "medicine_id": medicine_id}, limit=30)
    adc = sum(int(x["quantity_consumed"]) for x in consumption) / len(consumption) if consumption else 0
    return calculate_procurement(on_hand, 0, 0, adc, lead_days)
