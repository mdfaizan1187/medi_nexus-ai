import base64
import hashlib
import hmac
import json
import secrets
import time
from typing import Any

from fastapi import HTTPException

from app.core.config import get_settings


def _encode(value: bytes) -> str:
    return base64.urlsafe_b64encode(value).decode("ascii").rstrip("=")


def _decode(value: str) -> bytes:
    return base64.urlsafe_b64decode(value + "=" * (-len(value) % 4))


def create_demo_session() -> dict[str, Any]:
    settings = get_settings()

    if not settings.DEMO_MODE_ENABLED:
        raise HTTPException(status_code=403, detail="Demo access is disabled.")
    if len(settings.DEMO_TOKEN_SECRET) < 32:
        raise HTTPException(status_code=503, detail="Demo session is not configured.")

    now = int(time.time())
    ttl = max(300, min(int(settings.DEMO_TOKEN_TTL_SECONDS), 86400))
    payload = {
        "sub": "demo-viewer",
        "role": "demo_viewer",
        "iss": "medinexus-ai",
        "iat": now,
        "exp": now + ttl,
        "jti": secrets.token_urlsafe(16),
    }
    encoded = _encode(json.dumps(payload, separators=(",", ":")).encode("utf-8"))
    signature = hmac.new(
        settings.DEMO_TOKEN_SECRET.encode("utf-8"),
        encoded.encode("ascii"),
        hashlib.sha256,
    ).digest()

    return {
        "access_token": f"demo.{encoded}.{_encode(signature)}",
        "token_type": "bearer",
        "expires_in": ttl,
        "profile": {
            "id": "demo-viewer",
            "full_name": "Guest Demo",
            "email": None,
            "role": "demo_viewer",
            "facility_id": None,
            "is_active": True,
            "is_demo": True,
        },
    }


def verify_demo_token(token: str) -> dict[str, Any] | None:
    settings = get_settings()
    if not settings.DEMO_MODE_ENABLED or len(settings.DEMO_TOKEN_SECRET) < 32:
        return None

    try:
        prefix, encoded, supplied = token.split(".", 2)
        if prefix != "demo":
            return None

        expected = hmac.new(
            settings.DEMO_TOKEN_SECRET.encode("utf-8"),
            encoded.encode("ascii"),
            hashlib.sha256,
        ).digest()
        if not hmac.compare_digest(expected, _decode(supplied)):
            return None

        payload = json.loads(_decode(encoded))
        now = int(time.time())

        if (
            payload.get("iss") != "medinexus-ai"
            or payload.get("sub") != "demo-viewer"
            or payload.get("role") != "demo_viewer"
            or not isinstance(payload.get("iat"), int)
            or not isinstance(payload.get("exp"), int)
            or payload["iat"] > now
            or payload["exp"] <= now
            or payload["exp"] - payload["iat"] > 86400
        ):
            return None

        return payload
    except (ValueError, TypeError, KeyError, UnicodeDecodeError, json.JSONDecodeError):
        return None


def safe_rows(rows: list[dict], allowed_fields: set[str]) -> list[dict]:
    return [
        {key: value for key, value in row.items() if key in allowed_fields}
        for row in rows
    ]
