
import pytest

import app.services.inventory as inventory_service


class FakeResponse:
    def __init__(self, data):
        self.data = data


class FakeRPC:
    def __init__(self, response=None, error=None):
        self.response = response
        self.error = error
        self.function_name = None
        self.params = None

    def rpc(self, function_name, params):
        self.function_name = function_name
        self.params = params
        return self

    def execute(self):
        if self.error:
            raise self.error

        return FakeResponse(self.response)


@pytest.fixture
def valid_profile():
    return {
        "id": "user-123",
        "role": "facility_manager",
    }


@pytest.fixture
def valid_payload():
    return {
        "facility_id": "facility-123",
        "medicine_id": "medicine-123",
        "batch_number": "BATCH-001",
        "quantity_received": 100,
        "expiry_date": "2027-12-31",
        "unit_cost": 12.5,
        "storage_location": "Shelf A",
    }


@pytest.fixture
def fake_batch():
    return {
        "id": "batch-123",
        "facility_id": "facility-123",
        "medicine_id": "medicine-123",
        "batch_number": "BATCH-001",
        "quantity_received": 100,
        "quantity_available": 100,
        "status": "available",
    }


def setup_inventory_mocks(monkeypatch, fake_supabase):
    monkeypatch.setattr(
        inventory_service,
        "get_supabase_client",
        lambda: fake_supabase,
    )

    monkeypatch.setattr(
        inventory_service,
        "assert_facility_access",
        lambda profile, facility_id: None,
    )

    monkeypatch.setattr(
        inventory_service,
        "validate_batch_expiry",
        lambda expiry_date: None,
    )


def test_create_batch_success(
    monkeypatch,
    valid_profile,
    valid_payload,
    fake_batch,
):
    response = {
        "batch": fake_batch,
        "transaction": {
            "id": "transaction-123",
            "transaction_type": "receipt",
            "quantity": 100,
        },
    }

    fake_supabase = FakeRPC(response=response)
    setup_inventory_mocks(monkeypatch, fake_supabase)

    result = inventory_service.create_batch(
        valid_profile,
        valid_payload,
    )

    assert result == fake_batch
    assert fake_supabase.function_name == "receive_inventory_batch"
    assert fake_supabase.params["p_quantity"] == 100
    assert fake_supabase.params["p_performed_by"] == "user-123"
    assert fake_supabase.params["p_status"] == "available"


def test_create_batch_uses_initial_receipt_reason(
    monkeypatch,
    valid_profile,
    valid_payload,
    fake_batch,
):
    fake_supabase = FakeRPC(
        response={
            "batch": fake_batch,
            "transaction": {},
        }
    )

    setup_inventory_mocks(monkeypatch, fake_supabase)

    inventory_service.create_batch(valid_profile, valid_payload)

    assert fake_supabase.params["p_reason"] == "Initial stock receipt"


def test_create_batch_includes_received_at_when_provided(
    monkeypatch,
    valid_profile,
    valid_payload,
    fake_batch,
):
    valid_payload["received_at"] = "2026-12-10T10:00:00+00:00"

    fake_supabase = FakeRPC(
        response={
            "batch": fake_batch,
            "transaction": {},
        }
    )

    setup_inventory_mocks(monkeypatch, fake_supabase)

    inventory_service.create_batch(valid_profile, valid_payload)

    assert (
        fake_supabase.params["p_received_at"]
        == valid_payload["received_at"]
    )


def test_create_batch_omits_received_at_when_not_provided(
    monkeypatch,
    valid_profile,
    valid_payload,
    fake_batch,
):
    fake_supabase = FakeRPC(
        response={
            "batch": fake_batch,
            "transaction": {},
        }
    )

    setup_inventory_mocks(monkeypatch, fake_supabase)

    inventory_service.create_batch(valid_profile, valid_payload)

    assert "p_received_at" not in fake_supabase.params


def test_create_batch_propagates_database_error(
    monkeypatch,
    valid_profile,
    valid_payload,
):
    fake_supabase = FakeRPC(
        error=Exception("Duplicate batch number")
    )

    setup_inventory_mocks(monkeypatch, fake_supabase)

    with pytest.raises(Exception, match="Duplicate batch number"):
        inventory_service.create_batch(valid_profile, valid_payload)


def test_create_batch_rejects_empty_rpc_response(
    monkeypatch,
    valid_profile,
    valid_payload,
):
    fake_supabase = FakeRPC(response=None)
    setup_inventory_mocks(monkeypatch, fake_supabase)

    with pytest.raises(ValueError, match="Inventory receipt failed"):
        inventory_service.create_batch(valid_profile, valid_payload)


def test_create_batch_rejects_unauthorized_facility(
    monkeypatch,
    valid_profile,
    valid_payload,
):
    fake_supabase = FakeRPC(response={})

    def reject_access(profile, facility_id):
        raise PermissionError("Facility access denied")

    monkeypatch.setattr(
        inventory_service,
        "get_supabase_client",
        lambda: fake_supabase,
    )

    monkeypatch.setattr(
        inventory_service,
        "assert_facility_access",
        reject_access,
    )

    with pytest.raises(PermissionError, match="Facility access denied"):
        inventory_service.create_batch(valid_profile, valid_payload)

    assert fake_supabase.function_name is None
@pytest.fixture
def adjustment_payload():
    return {
        "facility_id": "facility-123",
        "batch_id": "batch-123",
        "adjustment_type": "adjustment_out",
        "quantity": 10,
        "reason": "Damaged stock correction",
    }


def test_adjust_stock_success(
    monkeypatch,
    valid_profile,
    adjustment_payload,
    fake_batch,
):
    fake_supabase = FakeRPC(
        response={
            "batch": fake_batch,
            "transaction": {"id": "transaction-123"},
            "audit": {"id": "audit-123"},
        }
    )

    setup_inventory_mocks(monkeypatch, fake_supabase)

    result = inventory_service.adjust_stock(
        valid_profile,
        adjustment_payload,
    )

    assert result == fake_batch
    assert fake_supabase.function_name == "adjust_inventory_stock"
    assert fake_supabase.params == {
        "p_batch_id": "batch-123",
        "p_facility_id": "facility-123",
        "p_adjustment_type": "adjustment_out",
        "p_quantity": 10,
        "p_performed_by": "user-123",
        "p_reason": "Damaged stock correction",
    }


def test_adjust_stock_rejects_empty_rpc_response(
    monkeypatch,
    valid_profile,
    adjustment_payload,
):
    fake_supabase = FakeRPC(response=None)
    setup_inventory_mocks(monkeypatch, fake_supabase)

    with pytest.raises(
        ValueError,
        match="Inventory adjustment failed",
    ):
        inventory_service.adjust_stock(
            valid_profile,
            adjustment_payload,
        )


def test_adjust_stock_propagates_database_error(
    monkeypatch,
    valid_profile,
    adjustment_payload,
):
    fake_supabase = FakeRPC(
        error=Exception("Insufficient stock")
    )
    setup_inventory_mocks(monkeypatch, fake_supabase)

    with pytest.raises(Exception, match="Insufficient stock"):
        inventory_service.adjust_stock(
            valid_profile,
            adjustment_payload,
        )


def test_adjust_stock_rejects_unauthorized_facility(
    monkeypatch,
    valid_profile,
    adjustment_payload,
):
    fake_supabase = FakeRPC(response={})

    def reject_access(profile, facility_id):
        raise PermissionError("Facility access denied")

    monkeypatch.setattr(
        inventory_service,
        "get_supabase_client",
        lambda: fake_supabase,
    )
    monkeypatch.setattr(
        inventory_service,
        "assert_facility_access",
        reject_access,
    )

    with pytest.raises(
        PermissionError,
        match="Facility access denied",
    ):
        inventory_service.adjust_stock(
            valid_profile,
            adjustment_payload,
        )

    assert fake_supabase.function_name is None