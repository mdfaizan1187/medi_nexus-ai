from fastapi import APIRouter, Depends, HTTPException
from app.core.permissions import get_current_profile, require_roles, INVENTORY_OFFICER, FACILITY_MANAGER, NETWORK_ADMIN, assert_facility_access
from app.schemas.inventory import ConsumptionCreate
from app.services.repository import Repository
from app.core.demo import safe_rows

SAFE_CONSUMPTION_FIELDS = {"id", "facility_id", "medicine_id", "consumption_date", "quantity_consumed", "created_at"}

router = APIRouter(prefix="/consumption", tags=["Consumption"])

@router.get("")
def list_consumption(facility_id: str, medicine_id: str | None = None,
                    profile: dict = Depends(get_current_profile)):
    assert_facility_access(profile, facility_id)
    filters = {"facility_id": facility_id}
    if medicine_id:
        filters["medicine_id"] = medicine_id
    rows = Repository("daily_consumption").list(filters)
    return safe_rows(rows, SAFE_CONSUMPTION_FIELDS) if profile["role"] == "demo_viewer" else rows

@router.post("")
def record_consumption(payload: ConsumptionCreate,
                       profile: dict = Depends(require_roles(INVENTORY_OFFICER, FACILITY_MANAGER, NETWORK_ADMIN))):
    assert_facility_access(profile, payload.facility_id)
    return Repository("daily_consumption").insert(payload.model_dump(mode="json"))
