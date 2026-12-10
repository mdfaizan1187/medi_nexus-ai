
from datetime import date, datetime, timezone
from decimal import Decimal
from typing import Any

from fastapi import HTTPException

from app.core.permissions import assert_facility_access
from app.core.serialization import quantity_to_json
from app.db.supabase import get_supabase_client
from app.engines.expiry import fefo_sort
from app.engines.inventory import calculate_batch_availability
from app.services.repository import Repository


RESERVATION_PAGE_SIZE = 500
RESERVATION_ID_CHUNK_SIZE = 100


def _decimal(value: Any) -> Decimal:
    """Convert a database quantity into a safe Decimal."""
    return Decimal(str(value or 0))


def _chunks(values: list[str], size: int = RESERVATION_ID_CHUNK_SIZE):
    """Split IDs into smaller groups for Supabase queries."""
    for index in range(0, len(values), size):
        yield values[index:index + size]


def _load_batch_reservations(
    batch_ids: list[str],
) -> list[dict]:
    """Load reservations in chunks and pages."""
    if not batch_ids:
        return []

    supabase = get_supabase_client()
    reservations = []

    for batch_chunk in _chunks(batch_ids):
        offset = 0

        while True:
            response = (
                supabase.table("inventory_reservations")
                .select("*")
                .in_("batch_id", batch_chunk)
                .range(
                    offset,
                    offset + RESERVATION_PAGE_SIZE - 1,
                )
                .execute()
            )

            rows = response.data or []
            reservations.extend(rows)

            if len(rows) < RESERVATION_PAGE_SIZE:
                break

            offset += RESERVATION_PAGE_SIZE

    return reservations


def _attach_availability(
    batches: list[dict],
    reservations: list[dict],
) -> list[dict]:
    """Attach reservation-aware availability to each batch."""
    reservations_by_batch = {}

    for reservation in reservations:
        batch_id = reservation.get("batch_id")
        reservations_by_batch.setdefault(batch_id, []).append(
            reservation
        )

    today = date.today()
    now = datetime.now(timezone.utc)

    enriched_batches = []

    for batch in batches:
        availability = calculate_batch_availability(
            batch,
            reservations_by_batch.get(batch["id"], []),
            today,
            now,
        )

        enriched_batches.append({
            **batch,
            "quantity_available": availability["physical_quantity"],
            "eligible_quantity": availability["eligible_quantity"],
            "reserved_quantity": availability["reserved_quantity"],
            "transferable_quantity": availability["transferable_quantity"],
            "is_eligible": availability["is_eligible"],
        })

    return enriched_batches


def list_batches(
    profile: dict,
    facility_id: str,
    medicine_id: str | None = None,
) -> list[dict]:
    """List facility batches with reservation-aware availability."""
    assert_facility_access(profile, facility_id)

    filters = {"facility_id": facility_id}

    if medicine_id:
        filters["medicine_id"] = medicine_id

    batches = Repository("inventory_batches").list(
        filters=filters,
        order_by="expiry_date",
    )

    batch_ids = [batch["id"] for batch in batches]

    reservations = _load_batch_reservations(batch_ids)

    enriched_batches = _attach_availability(
        batches,
        reservations,
    )

    return fefo_sort(enriched_batches)


def calculate_medicine_totals(
    batches: list[dict],
) -> dict[str, dict]:
    """Aggregate physical and transferable quantities by medicine."""
    totals = {}

    for batch in batches:
        medicine_id = batch["medicine_id"]

        if medicine_id not in totals:
            totals[medicine_id] = {
                "medicine_id": medicine_id,
                "quantity_available": Decimal("0"),
                "eligible_quantity": Decimal("0"),
                "reserved_quantity": Decimal("0"),
                "transferable_quantity": Decimal("0"),
            }

        medicine_totals = totals[medicine_id]

        medicine_totals["quantity_available"] += _decimal(
            batch.get("quantity_available")
        )
        medicine_totals["eligible_quantity"] += _decimal(
            batch.get("eligible_quantity")
        )
        medicine_totals["reserved_quantity"] += _decimal(
            batch.get("reserved_quantity")
        )
        medicine_totals["transferable_quantity"] += _decimal(
            batch.get("transferable_quantity")
        )

    return totals


def inventory_summary(
    profile: dict,
    facility_id: str,
) -> list[dict]:
    """Return reservation-aware inventory totals by medicine."""
    assert_facility_access(profile, facility_id)

    batches = Repository("inventory_batches").list(
        filters={"facility_id": facility_id},
        order_by="expiry_date",
    )

    batch_ids = [batch["id"] for batch in batches]
    reservations = _load_batch_reservations(batch_ids)

    enriched_batches = _attach_availability(
        batches,
        reservations,
    )

    totals = calculate_medicine_totals(enriched_batches)

    return [
        {
            key: (
                quantity_to_json(value)
                if key != "medicine_id"
                else value
            )
            for key, value in medicine_totals.items()
        }
        for medicine_totals in totals.values()
    ]


def validate_batch_expiry(expiry_date: date) -> None:
    """Reject inventory batches that are already expired."""
    if expiry_date < date.today():
        raise HTTPException(
            status_code=422,
            detail="Cannot receive an already-expired batch",
        )


def create_batch(profile: dict, payload: dict) -> dict:
    """Create an inventory batch and its receipt ledger entry atomically."""
    assert_facility_access(profile, payload["facility_id"])
    validate_batch_expiry(payload["expiry_date"])

    supabase = get_supabase_client()

    rpc_payload = {
        "p_facility_id": str(payload["facility_id"]),
        "p_medicine_id": str(payload["medicine_id"]),
        "p_batch_number": payload["batch_number"],
        "p_quantity": payload["quantity_received"],
        "p_expiry_date": payload["expiry_date"],
        "p_performed_by": str(profile["id"]),
        "p_unit_cost": payload.get("unit_cost"),
        "p_storage_location": payload.get("storage_location"),
        "p_status": "available",
        "p_reason": "Initial stock receipt",
    }

    if payload.get("received_at") is not None:
        rpc_payload["p_received_at"] = payload["received_at"]

    result = supabase.rpc(
        "receive_inventory_batch",
        rpc_payload,
    ).execute()

    if not result.data:
        raise ValueError("Inventory receipt failed")

    receipt_result = result.data

    if isinstance(receipt_result, list):
        receipt_result = receipt_result[0]

    return receipt_result["batch"]


def adjust_stock(profile: dict, payload: dict) -> dict:
    """Adjust batch stock and write ledger/audit records atomically."""
    assert_facility_access(profile, payload["facility_id"])

    supabase = get_supabase_client()

    rpc_payload = {
        "p_batch_id": str(payload["batch_id"]),
        "p_facility_id": str(payload["facility_id"]),
        "p_adjustment_type": payload["adjustment_type"],
        "p_quantity": payload["quantity"],
        "p_performed_by": str(profile["id"]),
        "p_reason": payload["reason"],
    }

    result = supabase.rpc(
        "adjust_inventory_stock",
        rpc_payload,
    ).execute()

    if not result.data:
        raise ValueError("Inventory adjustment failed")

    adjustment_result = result.data

    if isinstance(adjustment_result, list):
        adjustment_result = adjustment_result[0]

    return adjustment_result["batch"]
