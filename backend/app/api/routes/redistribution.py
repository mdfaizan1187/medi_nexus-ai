from fastapi import APIRouter, Depends
from app.core.permissions import get_current_profile, NETWORK_ADMIN
from app.services.repository import Repository
from app.core.demo import safe_rows

SAFE_BATCH_FIELDS = {"id", "facility_id", "medicine_id", "batch_number", "expiry_date", "quantity_received", "quantity_available", "status", "created_at"}

router = APIRouter(prefix="/redistribution", tags=["Redistribution"])

@router.get("/network-stock")
def network_stock(profile: dict = Depends(get_current_profile)):
    if profile["role"] == "demo_viewer":
        return safe_rows(Repository("inventory_batches").list(), SAFE_BATCH_FIELDS)
    if profile["role"] != NETWORK_ADMIN:
        # Facility users may only view their own facility's stock.
        return Repository("inventory_batches").list({"facility_id": profile["facility_id"]})
    return Repository("inventory_batches").list()
