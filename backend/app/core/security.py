from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from app.db.supabase import get_supabase_client
from app.core.demo import verify_demo_token

bearer_scheme = HTTPBearer(auto_error=False)

def get_access_token(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
) -> str:
    if credentials is None:
        raise HTTPException(status_code=401, detail="Bearer token required")
    return credentials.credentials

def get_current_user(token: str = Depends(get_access_token)) -> dict:
    if token.startswith("demo."):
        payload = verify_demo_token(token)
        if payload is None:
            raise HTTPException(status_code=401, detail="Invalid or expired demo token")
        return {
            "id": "demo-viewer",
            "email": None,
            "role": "demo_viewer",
            "is_demo": True,
        }

    try:
        user = get_supabase_client().auth.get_user(token).user
    except Exception:
        user = None

    if user is None:
        raise HTTPException(status_code=401, detail="Invalid or expired access token")

    return {"id": str(user.id), "email": user.email, "is_demo": False}
