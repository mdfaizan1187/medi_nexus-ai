from fastapi import APIRouter, Depends
from app.core.permissions import get_current_profile
from app.services.repository import Repository
from app.core.demo import safe_rows

SAFE_MEDICINE_FIELDS = {"id", "name", "generic_name", "brand_name", "category", "therapeutic_category", "strength", "dosage_form", "unit", "storage_conditions", "is_essential"}

router = APIRouter(prefix="/medicines", tags=["Medicines"])

@router.get("")
def list_medicines(profile: dict = Depends(get_current_profile)):
    rows = Repository("medicines").list()
    return safe_rows(rows, SAFE_MEDICINE_FIELDS) if profile["role"] == "demo_viewer" else rows
