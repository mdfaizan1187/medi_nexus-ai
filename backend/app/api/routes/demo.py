from fastapi import APIRouter

from app.core.demo import create_demo_session

router = APIRouter(prefix="/demo", tags=["Demo Access"])


@router.post("/session")
def create_session():
    return create_demo_session()
