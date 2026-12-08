from fastapi import APIRouter, Depends
from app.core.permissions import get_current_profile, require_roles, PROCUREMENT_OFFICER, FACILITY_MANAGER, NETWORK_ADMIN
from app.services.repository import Repository

router = APIRouter(prefix="/suppliers", tags=["Suppliers"])

@router.get("")
def suppliers(profile: dict = Depends(get_current_profile)):
    return Repository("suppliers").list()
