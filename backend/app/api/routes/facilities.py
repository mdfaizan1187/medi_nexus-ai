from fastapi import APIRouter, Depends, HTTPException
from app.core.permissions import get_current_profile, NETWORK_ADMIN
from app.services.repository import Repository
from app.core.demo import safe_rows

SAFE_FACILITY_FIELDS = {"id", "name", "facility_type", "facility_code", "city", "district", "state", "region", "status", "latitude", "longitude"}

router = APIRouter(prefix="/facilities", tags=["Facilities"])

@router.get("")
def list_facilities(profile: dict = Depends(get_current_profile)):
    if profile["role"] in {NETWORK_ADMIN, "demo_viewer"}:
        rows = Repository("facilities").list()
        return safe_rows(rows, SAFE_FACILITY_FIELDS) if profile["role"] == "demo_viewer" else rows
    facility = Repository("facilities").get(profile["facility_id"])
    return [facility] if facility else []

@router.get("/{facility_id}")
def get_facility(facility_id: str, profile: dict = Depends(get_current_profile)):
    if profile["role"] != "demo_viewer" and profile["role"] != NETWORK_ADMIN and str(profile["facility_id"]) != facility_id:
        raise HTTPException(status_code=403, detail="Facility access denied")
    facility = Repository("facilities").get(facility_id)
    if not facility:
        raise HTTPException(status_code=404, detail="Facility not found")
    if profile["role"] == "demo_viewer":
        return {key: value for key, value in facility.items() if key in SAFE_FACILITY_FIELDS}
    return facility
