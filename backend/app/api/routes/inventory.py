from fastapi import APIRouter, Depends
from app.core.permissions import get_current_profile, require_roles, INVENTORY_OFFICER, FACILITY_MANAGER, NETWORK_ADMIN
from app.schemas.inventory import BatchCreate
from app.services.inventory import list_batches, inventory_summary, create_batch
from app.core.demo import safe_rows

SAFE_BATCH_FIELDS = {"id", "facility_id", "medicine_id", "batch_number", "expiry_date", "quantity_received", "quantity_available", "status", "created_at"}

router = APIRouter(prefix="/inventory", tags=["Inventory"])

@router.get("/batches")
def batches(facility_id: str, medicine_id: str | None = None,
            profile: dict = Depends(get_current_profile)):
    rows = list_batches(profile, facility_id, medicine_id)
    return safe_rows(rows, SAFE_BATCH_FIELDS) if profile["role"] == "demo_viewer" else rows

@router.get("/summary")
def summary(facility_id: str, profile: dict = Depends(get_current_profile)):
    return inventory_summary(profile, facility_id)

@router.post("/batches")
def add_batch(payload: BatchCreate,
              profile: dict = Depends(require_roles(INVENTORY_OFFICER, FACILITY_MANAGER, NETWORK_ADMIN))):
    return create_batch(profile, payload.model_dump())
