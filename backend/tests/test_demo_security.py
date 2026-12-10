
import base64
import hashlib
import hmac
import json
import time
from types import SimpleNamespace

import pytest
from fastapi import HTTPException

import app.core.demo as demo


SECRET = "test-secret-key-that-is-at-least-32-characters-long"


def make_settings(
    enabled=True,
    secret=SECRET,
    ttl=7200,
):
    return SimpleNamespace(
        DEMO_MODE_ENABLED=enabled,
        DEMO_TOKEN_SECRET=secret,
        DEMO_TOKEN_TTL_SECONDS=ttl,
    )


def sign_payload(payload, secret=SECRET):
    encoded = demo._encode(
        json.dumps(payload, separators=(",", ":")).encode("utf-8")
    )

    signature = hmac.new(
        secret.encode("utf-8"),
        encoded.encode("ascii"),
        hashlib.sha256,
    ).digest()

    return f"demo.{encoded}.{demo._encode(signature)}"


def make_payload(**overrides):
    now = int(time.time())

    payload = {
        "sub": "demo-viewer",
        "role": "demo_viewer",
        "iss": "medinexus-ai",
        "iat": now,
        "exp": now + 3600,
        "jti": "test-token-id",
    }

    payload.update(overrides)
    return payload


# --------------------------------------------------
# Token creation
# --------------------------------------------------

def test_create_demo_session_success(monkeypatch):
    monkeypatch.setattr(
        demo,
        "get_settings",
        lambda: make_settings(),
    )

    result = demo.create_demo_session()

    assert result["token_type"] == "bearer"
    assert result["expires_in"] == 7200
    assert result["profile"]["id"] == "demo-viewer"
    assert result["profile"]["role"] == "demo_viewer"
    assert result["profile"]["is_demo"] is True
    assert result["profile"]["is_active"] is True

    token = result["access_token"]
    assert demo.verify_demo_token(token) is not None


def test_create_demo_session_disabled(monkeypatch):
    monkeypatch.setattr(
        demo,
        "get_settings",
        lambda: make_settings(enabled=False),
    )

    with pytest.raises(HTTPException) as exc:
        demo.create_demo_session()

    assert exc.value.status_code == 403


def test_create_demo_session_short_secret(monkeypatch):
    monkeypatch.setattr(
        demo,
        "get_settings",
        lambda: make_settings(secret="short"),
    )

    with pytest.raises(HTTPException) as exc:
        demo.create_demo_session()

    assert exc.value.status_code == 503


@pytest.mark.parametrize(
    "configured_ttl, expected_ttl",
    [
        (100, 300),
        (7200, 7200),
        (90000, 86400),
    ],
)
def test_create_demo_session_ttl_limits(
    monkeypatch,
    configured_ttl,
    expected_ttl,
):
    monkeypatch.setattr(
        demo,
        "get_settings",
        lambda: make_settings(ttl=configured_ttl),
    )

    result = demo.create_demo_session()

    assert result["expires_in"] == expected_ttl


# --------------------------------------------------
# Valid token verification
# --------------------------------------------------

def test_verify_valid_token(monkeypatch):
    monkeypatch.setattr(
        demo,
        "get_settings",
        lambda: make_settings(),
    )

    token = sign_payload(make_payload())

    result = demo.verify_demo_token(token)

    assert result is not None
    assert result["sub"] == "demo-viewer"
    assert result["role"] == "demo_viewer"


# --------------------------------------------------
# Invalid token verification
# --------------------------------------------------

def test_verify_tampered_signature(monkeypatch):
    monkeypatch.setattr(
        demo,
        "get_settings",
        lambda: make_settings(),
    )

    token = sign_payload(make_payload())

    parts = token.split(".")
    signature = parts[2]

    # Change the first character, which affects the decoded signature.
    replacement = "A" if signature[0] != "A" else "B"
    parts[2] = replacement + signature[1:]

    tampered = ".".join(parts)

    assert demo.verify_demo_token(tampered) is None


@pytest.mark.parametrize(
    "token",
    [
        "",
        "invalid",
        "demo",
        "wrong.prefix.signature",
        "demo.only-two-parts",
        "demo.a.b.c",
    ],
)
def test_verify_malformed_token(monkeypatch, token):
    monkeypatch.setattr(
        demo,
        "get_settings",
        lambda: make_settings(),
    )

    assert demo.verify_demo_token(token) is None


def test_verify_wrong_secret(monkeypatch):
    token = sign_payload(make_payload())

    monkeypatch.setattr(
        demo,
        "get_settings",
        lambda: make_settings(
            secret="different-secret-key-that-is-also-long-enough"
        ),
    )

    assert demo.verify_demo_token(token) is None


def test_verify_expired_token(monkeypatch):
    monkeypatch.setattr(
        demo,
        "get_settings",
        lambda: make_settings(),
    )

    payload = make_payload(
        iat=int(time.time()) - 7200,
        exp=int(time.time()) - 10,
    )

    assert demo.verify_demo_token(sign_payload(payload)) is None


def test_verify_future_issued_token(monkeypatch):
    monkeypatch.setattr(
        demo,
        "get_settings",
        lambda: make_settings(),
    )

    now = int(time.time())

    payload = make_payload(
        iat=now + 300,
        exp=now + 3600,
    )

    assert demo.verify_demo_token(sign_payload(payload)) is None


def test_verify_token_lifetime_exceeds_limit(monkeypatch):
    monkeypatch.setattr(
        demo,
        "get_settings",
        lambda: make_settings(),
    )

    now = int(time.time())

    payload = make_payload(
        iat=now,
        exp=now + 86401,
    )

    assert demo.verify_demo_token(sign_payload(payload)) is None


@pytest.mark.parametrize(
    "field, value",
    [
        ("iss", "wrong-issuer"),
        ("sub", "wrong-user"),
        ("role", "admin"),
    ],
)
def test_verify_invalid_claims(monkeypatch, field, value):
    monkeypatch.setattr(
        demo,
        "get_settings",
        lambda: make_settings(),
    )

    payload = make_payload(**{field: value})

    assert demo.verify_demo_token(sign_payload(payload)) is None


@pytest.mark.parametrize(
    "field, value",
    [
        ("iat", "invalid"),
        ("exp", "invalid"),
        ("iat", None),
        ("exp", None),
    ],
)
def test_verify_invalid_timestamps(monkeypatch, field, value):
    monkeypatch.setattr(
        demo,
        "get_settings",
        lambda: make_settings(),
    )

    payload = make_payload(**{field: value})

    assert demo.verify_demo_token(sign_payload(payload)) is None


def test_verify_disabled_demo_mode(monkeypatch):
    token = sign_payload(make_payload())

    monkeypatch.setattr(
        demo,
        "get_settings",
        lambda: make_settings(enabled=False),
    )

    assert demo.verify_demo_token(token) is None


def test_verify_unconfigured_secret(monkeypatch):
    token = sign_payload(make_payload())

    monkeypatch.setattr(
        demo,
        "get_settings",
        lambda: make_settings(secret="short"),
    )

    assert demo.verify_demo_token(token) is None


# --------------------------------------------------
# Safe data projection
# --------------------------------------------------

def test_safe_rows_removes_restricted_fields():
    rows = [
        {
            "id": "facility-1",
            "name": "Hospital A",
            "internal_notes": "Private information",
            "api_key": "secret",
        }
    ]

    result = demo.safe_rows(
        rows,
        {"id", "name"},
    )

    assert result == [
        {
            "id": "facility-1",
            "name": "Hospital A",
        }
    ]


def test_safe_rows_empty_input():
    assert demo.safe_rows([], {"id", "name"}) == []


def test_safe_rows_does_not_modify_original_data():
    rows = [
        {
            "id": "facility-1",
            "name": "Hospital A",
            "secret": "hidden",
        }
    ]

    original = [row.copy() for row in rows]

    demo.safe_rows(rows, {"id", "name"})

    assert rows == original
