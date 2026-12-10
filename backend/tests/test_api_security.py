
import pytest
from fastapi.testclient import TestClient

import app.main as main_module


VALID_TOKEN = "demo.test.signature"
INVALID_TOKEN = "demo.invalid.signature"


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setattr(
        main_module,
        "verify_demo_token",
        lambda token: (
            {"sub": "demo-viewer", "role": "demo_viewer"}
            if token == VALID_TOKEN
            else None
        ),
    )

    return TestClient(
        main_module.app,
        raise_server_exceptions=False,
    )


def demo_headers(token=VALID_TOKEN):
    return {"Authorization": f"Bearer {token}"}


# --------------------------------------------------
# Invalid token protection
# --------------------------------------------------

def test_invalid_demo_token_returns_401(client):
    response = client.get(
        "/api/v1/facilities",
        headers=demo_headers(INVALID_TOKEN),
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid or expired demo token."


def test_malformed_demo_token_returns_401(client):
    response = client.get(
        "/api/v1/facilities",
        headers={"Authorization": "Bearer demo."},
    )

    assert response.status_code == 401


# --------------------------------------------------
# Guest read restrictions
# --------------------------------------------------

@pytest.mark.parametrize(
    "path",
    [
        "/api/v1/suppliers",
        "/api/v1/alerts/expiry",
        "/api/v1/analytics/facility",
    ],
)
def test_guest_cannot_access_restricted_get_routes(client, path):
    response = client.get(
        path,
        headers=demo_headers(),
    )

    assert response.status_code == 403
    assert "read-only" in response.json()["detail"].lower()


# --------------------------------------------------
# Guest write restrictions
# --------------------------------------------------

@pytest.mark.parametrize(
    "path",
    [
        "/api/v1/inventory/batches",
        "/api/v1/consumption",
        "/api/v1/suppliers",
        "/api/v1/procurement/recommendation",
        "/api/v1/facilities",
    ],
)
def test_guest_cannot_modify_application_data(client, path):
    response = client.post(
        path,
        headers=demo_headers(),
        json={},
    )

    assert response.status_code == 403


@pytest.mark.parametrize(
    "method",
    ["PUT", "PATCH", "DELETE"],
)
def test_guest_cannot_use_write_methods(client, method):
    response = client.request(
        method,
        "/api/v1/inventory/batches",
        headers=demo_headers(),
    )

    assert response.status_code == 403


# --------------------------------------------------
# Guest allowed-route middleware checks
# --------------------------------------------------

def test_allowed_read_path_passes_demo_middleware(client):
    response = client.get(
        "/api/v1/facilities/__middleware_probe__/unmatched",
        headers=demo_headers(),
    )

    # The middleware allows this path.
    # The router has no matching endpoint, so FastAPI returns 404.
    assert response.status_code == 404


def test_guest_simulation_passes_middleware(client):
    response = client.post(
        "/api/v1/simulations",
        headers=demo_headers(),
        json={},
    )

    # The simulation route is allowed through the middleware.
    # Its own validation/authentication may return another status.
    assert response.status_code != 403


def test_unmatched_simulation_subpath_is_blocked(client):
    response = client.post(
        "/api/v1/simulations/unmatched",
        headers=demo_headers(),
        json={},
    )

    assert response.status_code == 403


# --------------------------------------------------
# Non-demo request behavior
# --------------------------------------------------

def test_non_demo_request_is_not_blocked_by_demo_middleware(client):
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["project"] == "MediNexus AI"


def test_non_demo_request_to_unknown_route_returns_404(client):
    response = client.get("/api/v1/unknown-test-route")

    assert response.status_code == 404
