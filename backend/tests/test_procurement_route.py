
import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.core.permissions import get_current_profile
import app.api.routes.inventory as inventory_route


@pytest.fixture
def client():
    app.dependency_overrides.clear()

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


@pytest.fixture
def valid_profile():
    return {
        "id": "user-123",
        "role": "facility_manager",
        "facility_id": "facility-123",
        "is_active": True,
    }


@pytest.fixture
def adjustment_payload():
    return {
        "facility_id": "facility-123",
        "batch_id": "batch-123",
        "adjustment_type": "adjustment_out",
        "quantity": 10,
        "reason": "Damaged stock correction",
    }


@pytest.fixture
def adjusted_batch():
    return {
        "id": "batch-123",
        "facility_id": "facility-123",
        "medicine_id": "medicine-123",
        "batch_number": "BATCH-001",
        "quantity_received": 100,
        "quantity_available": 90,
        "eligible_quantity": 90,
        "reserved_quantity": 0,
        "transferable_quantity": 90,
        "is_eligible": True,
        "status": "available",
    }


def override_profile(profile):
    app.dependency_overrides[get_current_profile] = lambda: profile


def test_adjustment_endpoint_success(
    client,
    valid_profile,
    adjustment_payload,
    adjusted_batch,
    monkeypatch,
):
    override_profile(valid_profile)

    captured = {}

    def fake_adjust_stock(profile, payload):
        captured["profile"] = profile
        captured["payload"] = payload
        return adjusted_batch

    monkeypatch.setattr(
        inventory_route,
        "adjust_stock",
        fake_adjust_stock,
    )

    response = client.post(
        "/api/v1/inventory/adjustments",
        json=adjustment_payload,
    )

    assert response.status_code == 200
    assert response.json()["id"] == "batch-123"
    assert response.json()["quantity_available"] == 90
    assert response.json()["quantity_received"] == 100
    assert captured["profile"] == valid_profile
    assert captured["payload"] == adjustment_payload


@pytest.mark.parametrize(
    "adjustment_type",
    ["invalid_type", "receipt", "consumption"],
)
def test_adjustment_endpoint_rejects_invalid_type(
    client,
    valid_profile,
    adjustment_payload,
    adjustment_type,
):
    override_profile(valid_profile)
    adjustment_payload["adjustment_type"] = adjustment_type

    response = client.post(
        "/api/v1/inventory/adjustments",
        json=adjustment_payload,
    )

    assert response.status_code == 422


@pytest.mark.parametrize("quantity", [0, -1])
def test_adjustment_endpoint_rejects_invalid_quantity(
    client,
    valid_profile,
    adjustment_payload,
    quantity,
):
    override_profile(valid_profile)
    adjustment_payload["quantity"] = quantity

    response = client.post(
        "/api/v1/inventory/adjustments",
        json=adjustment_payload,
    )

    assert response.status_code == 422


def test_adjustment_endpoint_rejects_unauthorized_role(
    client,
    adjustment_payload,
):
    unauthorized_profile = {
        "id": "user-456",
        "role": "procurement_officer",
        "facility_id": "facility-123",
        "is_active": True,
    }

    override_profile(unauthorized_profile)

    response = client.post(
        "/api/v1/inventory/adjustments",
        json=adjustment_payload,
    )

    assert response.status_code == 403
    assert response.json()["detail"] == "Insufficient permissions"
