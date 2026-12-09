from fastapi import Depends, HTTPException
from app.core.security import get_current_user
from app.db.supabase import get_supabase_client

NETWORK_ADMIN = "network_admin"
FACILITY_MANAGER = "facility_manager"
INVENTORY_OFFICER = "inventory_officer"
PROCUREMENT_OFFICER = "procurement_officer"
VALID_ROLES = {NETWORK_ADMIN, FACILITY_MANAGER, INVENTORY_OFFICER, PROCUREMENT_OFFICER}

def get_current_profile(user: dict = Depends(get_current_user)) -> dict:
    if user.get("is_demo"):
        return {
            "id": "demo-viewer",
            "auth_user_id": "demo-viewer",
            "full_name": "Guest Demo",
            "email": None,
            "role": "demo_viewer",
            "facility_id": None,
            "is_active": True,
            "is_demo": True,
        }
    try:
        response = (get_supabase_client().table("profiles")
            .select("id,auth_user_id,full_name,email,role,facility_id,is_active")
            .eq("auth_user_id", user["id"]).limit(1).execute())
    except Exception:
        raise HTTPException(status_code=503, detail="Unable to load user profile")
    if not response.data:
        raise HTTPException(status_code=403, detail="Profile not provisioned")
    profile = response.data[0]
    if not profile.get("is_active"):
        raise HTTPException(status_code=403, detail="Account is inactive")
    if profile.get("role") not in VALID_ROLES:
        raise HTTPException(status_code=403, detail="Invalid account role")
    if profile["role"] == NETWORK_ADMIN and profile.get("facility_id") is not None:
        raise HTTPException(status_code=403, detail="Network admin cannot be facility-bound")
    if profile["role"] != NETWORK_ADMIN and not profile.get("facility_id"):
        raise HTTPException(status_code=403, detail="Facility assignment required")
    return profile

def require_roles(*roles: str):
    def checker(profile: dict = Depends(get_current_profile)) -> dict:
        if profile["role"] not in roles:
            raise HTTPException(status_code=403, detail="Insufficient permissions")
        return profile
    return checker

def assert_facility_access(profile: dict, facility_id: str) -> None:
    if profile.get("role") == "demo_viewer":
        return
    if profile["role"] != NETWORK_ADMIN and str(profile["facility_id"]) != str(facility_id):
        raise HTTPException(status_code=403, detail="Access denied for this facility")
