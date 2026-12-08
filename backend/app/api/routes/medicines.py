from fastapi import APIRouter, Depends
from app.core.permissions import get_current_profile
from app.services.repository import Repository

router = APIRouter(prefix="/medicines", tags=["Medicines"])

@router.get("")
def list_medicines(profile: dict = Depends(get_current_profile)):
    return Repository("medicines").list()
