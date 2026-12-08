from fastapi import APIRouter, Depends, HTTPException
from app.core.permissions import get_current_profile, NETWORK_ADMIN
from app.services.repository import Repository

router = APIRouter(prefix="/facilities", tags=["Facilities"])

@router.get("")
def list_facilities(profile: dict = Depends(get_current_profile)):
    if profile["role"] == NETWORK_ADMIN:
        return Repository("facilities").list()
    facility = Repository("facilities").get(profile["facility_id"])
    return [facility] if facility else []

@router.get("/{facility_id}")
def get_facility(facility_id: str, profile: dict = Depends(get_current_profile)):
    if profile["role"] != NETWORK_ADMIN and str(profile["facility_id"]) != facility_id:
        raise HTTPException(status_code=403, detail="Facility access denied")
    facility = Repository("facilities").get(facility_id)
    if not facility:
        raise HTTPException(status_code=404, detail="Facility not found")
    return facility
