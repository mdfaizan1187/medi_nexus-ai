from fastapi import APIRouter, Depends
from app.core.permissions import get_current_profile
from app.services.repository import Repository

router = APIRouter(prefix="/alerts", tags=["Alerts"])

@router.get("/expiry")
def expiry_alerts(profile: dict = Depends(get_current_profile)):
    if profile["role"] == "network_admin":
        return Repository("expiry_alerts").list()
    return Repository("expiry_alerts").list()
