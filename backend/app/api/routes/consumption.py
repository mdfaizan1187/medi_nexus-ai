from fastapi import APIRouter, Depends, HTTPException
from app.core.permissions import get_current_profile, require_roles, INVENTORY_OFFICER, FACILITY_MANAGER, NETWORK_ADMIN, assert_facility_access
from app.schemas.inventory import ConsumptionCreate
from app.services.repository import Repository

router = APIRouter(prefix="/consumption", tags=["Consumption"])

@router.get("")
def list_consumption(facility_id: str, medicine_id: str | None = None,
                    profile: dict = Depends(get_current_profile)):
    assert_facility_access(profile, facility_id)
    filters = {"facility_id": facility_id}
    if medicine_id:
        filters["medicine_id"] = medicine_id
    return Repository("daily_consumption").list(filters)

@router.post("")
def record_consumption(payload: ConsumptionCreate,
                       profile: dict = Depends(require_roles(INVENTORY_OFFICER, FACILITY_MANAGER, NETWORK_ADMIN))):
    assert_facility_access(profile, payload.facility_id)
    return Repository("daily_consumption").insert(payload.model_dump(mode="json"))
