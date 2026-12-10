
import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient

import app.main as main_module
import app.api.routes.simulations as simulations_module
from app.core.permissions import NETWORK_ADMIN
from app.services.repository import Repository


DEMO_TOKEN = "demo.test.signature"

VALID_PAYLOAD = {
    "scenario_name": "Demand increase test",
    "scenario_type": "demand_simulation",
    "facility_id": "facility-001",
    "medicine_id": "medicine-001",
    "demand_multiplier": 1.5,
    "supply_adjustment": 0,
    "horizon_days": 14,
}


@pytest.fixture
def client():
    main_module.app.dependency_overrides.clear()

    with TestClient(
        main_module.app,
        raise_server_exceptions=False,
    ) as test_client:
        yield test_client

    main_module.app.dependency_overrides.clear()


def set_profile(profile):
    main_module.app.dependency_overrides[
        simulations_module.get_current_profile
    ] = lambda: profile


def guest_profile():
    return {
        "id": "demo-viewer",
        "role": "demo_viewer",
        "facility_id": None,
        "is_demo": True,
    }


def admin_profile():
    return {
        "id": "admin-001",
        "role": NETWORK_ADMIN,
        "facility_id": None,
    }


def demo_headers():
    return {"Authorization": f"Bearer {DEMO_TOKEN}"}


# --------------------------------------------------
# Guest simulation tests
# --------------------------------------------------

def test_guest_simulation_succeeds_without_database_write(
    client, monkeypatch
):
    set_profile(guest_profile())

    monkeypatch.setattr(
        main_module,
        "verify_demo_token",
        lambda token: {"sub": "demo-viewer", "role": "demo_viewer"},
    )

    monkeypatch.setattr(
        simulations_module,
        "assert_facility_access",
        lambda profile, facility_id: None,
    )

    def unexpected_insert(self, data):
        pytest.fail("Guest simulation must not insert database records")

    monkeypatch.setattr(Repository, "insert", unexpected_insert)

    response = client.post(
        "/api/v1/simulations",
        headers=demo_headers(),
        json=VALID_PAYLOAD,
    )

    assert response.status_code == 200

    body = response.json()

    assert body["demo"] is True
    assert body["record"] is None
    assert body["result"]["status"] == "simulated_only"
    assert "without saving" in body["message"].lower()


def test_guest_simulation_requires_medicine(client, monkeypatch):
    set_profile(guest_profile())

    monkeypatch.setattr(
        main_module,
        "verify_demo_token",
        lambda token: {"sub": "demo-viewer", "role": "demo_viewer"},
    )

    monkeypatch.setattr(
        simulations_module,
        "assert_facility_access",
        lambda profile, facility_id: None,
    )

    payload = {
        **VALID_PAYLOAD,
        "medicine_id": None,
    }

    response = client.post(
        "/api/v1/simulations",
        headers=demo_headers(),
        json=payload,
    )

    assert response.status_code == 422
    assert "facility and medicine are required" in response.json()["detail"]


def test_guest_simulation_requires_facility(client, monkeypatch):
    set_profile(guest_profile())

    monkeypatch.setattr(
        main_module,
        "verify_demo_token",
        lambda token: {"sub": "demo-viewer", "role": "demo_viewer"},
    )

    payload = {
        **VALID_PAYLOAD,
        "facility_id": None,
    }

    response = client.post(
        "/api/v1/simulations",
        headers=demo_headers(),
        json=payload,
    )

    assert response.status_code == 422


# --------------------------------------------------
# Staff simulation tests
# --------------------------------------------------

def test_admin_simulation_saves_record(client, monkeypatch):
    set_profile(admin_profile())

    inserted_records = []

    def fake_insert(self, data):
        inserted_records.append(data)
        return {"id": "simulation-001", **data}

    monkeypatch.setattr(Repository, "insert", fake_insert)

    payload = {
        **VALID_PAYLOAD,
        "facility_id": None,
        "medicine_id": None,
    }

    response = client.post(
        "/api/v1/simulations",
        json=payload,
    )

    assert response.status_code == 200
    assert len(inserted_records) == 1

    body = response.json()

    assert body["record"]["id"] == "simulation-001"
    assert body["result"]["status"] == "simulated_only"
    assert body["record"]["created_by"] == "admin-001"


# --------------------------------------------------
# Facility authorization tests
# --------------------------------------------------

def test_guest_cannot_simulate_without_facility(client, monkeypatch):
    set_profile(guest_profile())

    monkeypatch.setattr(
        main_module,
        "verify_demo_token",
        lambda token: {"sub": "demo-viewer", "role": "demo_viewer"},
    )

    response = client.post(
        "/api/v1/simulations",
        headers=demo_headers(),
        json={
            **VALID_PAYLOAD,
            "facility_id": None,
        },
    )

    assert response.status_code == 422


def test_facility_access_denial_blocks_simulation(
    client, monkeypatch
):
    profile = {
        "id": "manager-001",
        "role": "facility_manager",
        "facility_id": "facility-001",
    }

    set_profile(profile)

    def deny_facility_access(profile, facility_id):
        raise HTTPException(
            status_code=403,
            detail="Facility access denied",
        )

    monkeypatch.setattr(
        simulations_module,
        "assert_facility_access",
        deny_facility_access,
    )

    def unexpected_insert(self, data):
        pytest.fail("Unauthorized simulation must not be saved")

    monkeypatch.setattr(Repository, "insert", unexpected_insert)

    response = client.post(
        "/api/v1/simulations",
        json=VALID_PAYLOAD,
    )

    assert response.status_code == 403
    assert response.json()["detail"] == "Facility access denied"


# --------------------------------------------------
# Request validation tests
# --------------------------------------------------

def test_simulation_rejects_invalid_horizon(client, monkeypatch):
    set_profile(admin_profile())

    response = client.post(
        "/api/v1/simulations",
        json={
            **VALID_PAYLOAD,
            "facility_id": None,
            "horizon_days": 120,
        },
    )

    assert response.status_code == 422


def test_simulation_rejects_missing_scenario_name(client):
    set_profile(admin_profile())

    payload = {
        **VALID_PAYLOAD,
        "scenario_name": "",
    }

    response = client.post(
        "/api/v1/simulations",
        json=payload,
    )

    assert response.status_code == 422
