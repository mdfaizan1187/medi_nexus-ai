from fastapi import APIRouter, Depends

from app.api.dependencies import get_current_profile

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.get("/me")
def get_my_profile(profile=Depends(get_current_profile)):
    return {
        "status": "success",
        "profile": profile
    }