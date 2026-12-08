from fastapi import APIRouter, Depends
from app.core.permissions import get_current_profile

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.get("/me")
def me(profile: dict = Depends(get_current_profile)):
    return {"status": "success", "profile": profile}
