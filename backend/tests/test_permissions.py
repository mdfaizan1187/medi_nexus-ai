
import pytest
from types import SimpleNamespace
from fastapi import HTTPException

import app.core.permissions as permissions


# --------------------------------------------------
# Test helpers
# --------------------------------------------------

def make_profile(
    role="facility_manager",
    facility_id="facility-001",
    is_active=True,
):
    return {
        "id": "profile-001",
        "auth_user_id": "auth-001",
        "full_name": "Test User",
        "email": "test@example.com",
        "role": role,
        "facility_id": facility_id,
        "is_active": is_active,
    }


class FakeQuery:
    def __init__(self, response=None, error=None):
        self.response = response
        self.error = error
        self.filters = []

    def select(self, fields):
        return self

    def eq(self, field, value):
        self.filters.append((field, value))
        return self

    def limit(self, count):
        return self

    def execute(self):
        if self.error:
            raise self.error
        return self.response


class FakeSupabase:
    def __init__(self, response=None, error=None):
        self.query = FakeQuery(response, error)

    def table(self, name):
        assert name == "profiles"
        return self.query


def mock_supabase(monkeypatch, response=None, error=None):
    client = FakeSupabase(response, error)

    monkeypatch.setattr(
        permissions,
        "get_supabase_client",
        lambda: client,
    )

    return client


# --------------------------------------------------
# Guest profile
# --------------------------------------------------

def test_demo_user_gets_demo_profile():
    user = {"id": "demo-viewer", "is_demo": True}

    result = permissions.get_current_profile(user)

    assert result["id"] == "demo-viewer"
    assert result["role"] == "demo_viewer"
    assert result["is_demo"] is True
    assert result["is_active"] is True
    assert result["facility_id"] is None


# --------------------------------------------------
# Normal profile lookup
# --------------------------------------------------

def test_valid_facility_manager_profile(monkeypatch):
    profile = make_profile()

    mock_supabase(
        monkeypatch,
        response=SimpleNamespace(data=[profile]),
    )

    result = permissions.get_current_profile({"id": "auth-001"})

    assert result == profile


def test_valid_network_admin_profile(monkeypatch):
    profile = make_profile(
        role=permissions.NETWORK_ADMIN,
        facility_id=None,
    )

    mock_supabase(
        monkeypatch,
        response=SimpleNamespace(data=[profile]),
    )

    result = permissions.get_current_profile({"id": "auth-001"})

    assert result["role"] == permissions.NETWORK_ADMIN


def test_profile_lookup_uses_auth_user_id(monkeypatch):
    profile = make_profile()

    client = mock_supabase(
        monkeypatch,
        response=SimpleNamespace(data=[profile]),
    )

    permissions.get_current_profile({"id": "auth-001"})

    assert ("auth_user_id", "auth-001") in client.query.filters


# --------------------------------------------------
# Profile lookup failures
# --------------------------------------------------

def test_supabase_failure_returns_503(monkeypatch):
    mock_supabase(
        monkeypatch,
        error=RuntimeError("Database unavailable"),
    )

    with pytest.raises(HTTPException) as exc:
        permissions.get_current_profile({"id": "auth-001"})

    assert exc.value.status_code == 503


def test_missing_profile_returns_403(monkeypatch):
    mock_supabase(
        monkeypatch,
        response=SimpleNamespace(data=[]),
    )

    with pytest.raises(HTTPException) as exc:
        permissions.get_current_profile({"id": "auth-001"})

    assert exc.value.status_code == 403
    assert exc.value.detail == "Profile not provisioned"


# --------------------------------------------------
# Account validation
# --------------------------------------------------

def test_inactive_account_is_rejected(monkeypatch):
    profile = make_profile(is_active=False)

    mock_supabase(
        monkeypatch,
        response=SimpleNamespace(data=[profile]),
    )

    with pytest.raises(HTTPException) as exc:
        permissions.get_current_profile({"id": "auth-001"})

    assert exc.value.status_code == 403
    assert exc.value.detail == "Account is inactive"


def test_invalid_role_is_rejected(monkeypatch):
    profile = make_profile(role="unknown_role")

    mock_supabase(
        monkeypatch,
        response=SimpleNamespace(data=[profile]),
    )

    with pytest.raises(HTTPException) as exc:
        permissions.get_current_profile({"id": "auth-001"})

    assert exc.value.status_code == 403
    assert exc.value.detail == "Invalid account role"


def test_network_admin_cannot_have_facility(monkeypatch):
    profile = make_profile(
        role=permissions.NETWORK_ADMIN,
        facility_id="facility-001",
    )

    mock_supabase(
        monkeypatch,
        response=SimpleNamespace(data=[profile]),
    )

    with pytest.raises(HTTPException) as exc:
        permissions.get_current_profile({"id": "auth-001"})

    assert exc.value.status_code == 403
    assert exc.value.detail == "Network admin cannot be facility-bound"


@pytest.mark.parametrize(
    "role",
    [
        permissions.FACILITY_MANAGER,
        permissions.INVENTORY_OFFICER,
        permissions.PROCUREMENT_OFFICER,
    ],
)
def test_facility_roles_require_assignment(monkeypatch, role):
    profile = make_profile(role=role, facility_id=None)

    mock_supabase(
        monkeypatch,
        response=SimpleNamespace(data=[profile]),
    )

    with pytest.raises(HTTPException) as exc:
        permissions.get_current_profile({"id": "auth-001"})

    assert exc.value.status_code == 403
    assert exc.value.detail == "Facility assignment required"


# --------------------------------------------------
# Role-based authorization
# --------------------------------------------------

def test_require_roles_allows_authorized_role():
    checker = permissions.require_roles(
        permissions.NETWORK_ADMIN,
        permissions.FACILITY_MANAGER,
    )

    profile = make_profile(role=permissions.FACILITY_MANAGER)

    assert checker(profile) == profile


def test_require_roles_rejects_unauthorized_role():
    checker = permissions.require_roles(
        permissions.NETWORK_ADMIN,
    )

    profile = make_profile(role=permissions.FACILITY_MANAGER)

    with pytest.raises(HTTPException) as exc:
        checker(profile)

    assert exc.value.status_code == 403
    assert exc.value.detail == "Insufficient permissions"


# --------------------------------------------------
# Facility authorization
# --------------------------------------------------

def test_demo_user_can_access_facility():
    profile = {
        "role": "demo_viewer",
        "facility_id": None,
    }

    assert permissions.assert_facility_access(
        profile,
        "facility-001",
    ) is None


def test_network_admin_can_access_any_facility():
    profile = {
        "role": permissions.NETWORK_ADMIN,
        "facility_id": None,
    }

    assert permissions.assert_facility_access(
        profile,
        "facility-999",
    ) is None


def test_manager_can_access_assigned_facility():
    profile = make_profile(
        role=permissions.FACILITY_MANAGER,
        facility_id="facility-001",
    )

    assert permissions.assert_facility_access(
        profile,
        "facility-001",
    ) is None


def test_manager_cannot_access_another_facility():
    profile = make_profile(
        role=permissions.FACILITY_MANAGER,
        facility_id="facility-001",
    )

    with pytest.raises(HTTPException) as exc:
        permissions.assert_facility_access(
            profile,
            "facility-999",
        )

    assert exc.value.status_code == 403
    assert exc.value.detail == "Access denied for this facility"


def test_facility_access_compares_string_ids():
    profile = make_profile(
        role=permissions.FACILITY_MANAGER,
        facility_id=123,
    )

    assert permissions.assert_facility_access(
        profile,
        "123",
    ) is None
