from fastapi import HTTPException
from app.services.repository import Repository
from app.core.permissions import assert_facility_access
from app.engines.expiry import fefo_sort

def list_batches(profile: dict, facility_id: str, medicine_id: str | None = None):
    assert_facility_access(profile, facility_id)
    filters = {"facility_id": facility_id}
    if medicine_id:
        filters["medicine_id"] = medicine_id
    batches = Repository("inventory_batches").list(filters)
    return fefo_sort(batches)

def inventory_summary(profile: dict, facility_id: str):
    batches = list_batches(profile, facility_id)
    totals = {}
    for batch in batches:
        medicine_id = batch["medicine_id"]
        totals[medicine_id] = totals.get(medicine_id, 0) + int(batch.get("quantity_available") or 0)
    return [{"medicine_id": key, "quantity_available": value} for key, value in totals.items()]

def create_batch(profile: dict, payload: dict):
    assert_facility_access(profile, payload["facility_id"])
    if payload["expiry_date"] < __import__("datetime").date.today():
        raise HTTPException(status_code=422, detail="Cannot receive an already-expired batch")
    payload = {**payload, "quantity_available": payload["quantity_received"], "status": "active"}
    return Repository("inventory_batches").insert(payload)
