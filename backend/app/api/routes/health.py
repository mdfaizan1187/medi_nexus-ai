from fastapi import APIRouter
from app.db.supabase import get_supabase_client

router = APIRouter(tags=["Health"])

@router.get("/health")
def health():
    return {"status": "healthy", "service": "MediNexus AI API"}

@router.get("/health/database")
def database_health():
    try:
        get_supabase_client().table("facilities").select("id").limit(1).execute()
        return {"status": "connected", "database": "supabase"}
    except Exception as exc:
        return {"status": "unavailable", "detail": str(exc)}
