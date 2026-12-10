
from collections import defaultdict
from datetime import date, datetime, timezone
from decimal import Decimal, InvalidOperation
from typing import Any


def to_quantity(value: Any) -> Decimal:
    """Convert a database quantity into a finite, non-negative Decimal."""
    try:
        quantity = Decimal(str(value))
    except (InvalidOperation, ValueError, TypeError):
        raise ValueError("Quantity must be a valid number")

    if not quantity.is_finite():
        raise ValueError("Quantity must be finite")

    if quantity < 0:
        raise ValueError("Quantity cannot be negative")

    return quantity


def parse_expiry_date(value: Any) -> date:
    """Parse a batch expiry date."""
    if isinstance(value, datetime):
        return value.date()

    if isinstance(value, date):
        return value

    try:
        return date.fromisoformat(str(value))
    except (ValueError, TypeError):
        raise ValueError("Batch must have a valid expiry date")


def parse_datetime(value: Any) -> datetime:
    """Parse a timestamp and normalize it to UTC."""
    if isinstance(value, str):
        try:
            value = datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError:
            raise ValueError("Reservation must have a valid expiry timestamp")

    if not isinstance(value, datetime):
        raise ValueError("Reservation must have a valid expiry timestamp")

    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)

    return value.astimezone(timezone.utc)


def is_reservation_active(
    reservation: dict,
    current_time: datetime,
) -> bool:
    """Check whether a reservation still consumes stock capacity."""
    if reservation.get("status") != "active":
        return False

    expires_at = reservation.get("expires_at")

    if expires_at is None:
        return True

    expiry_time = parse_datetime(expires_at)
    return expiry_time > current_time


def calculate_batch_availability(
    batch: dict,
    reservations: list[dict],
    today: date | None = None,
    now: datetime | None = None,
) -> dict:
    """
    Calculate physical, eligible, reserved and transferable stock
    for one inventory batch.
    """
    today = today or date.today()
    now = now or datetime.now(timezone.utc)
    now = parse_datetime(now)

    physical_quantity = to_quantity(
        batch.get("quantity_available", 0)
    )

    expiry_date = parse_expiry_date(batch.get("expiry_date"))
    batch_status = batch.get("status")

    eligible = (
        batch_status == "available"
        and expiry_date >= today
    )

    eligible_quantity = (
        physical_quantity if eligible else Decimal("0")
    )

    reserved_quantity = Decimal("0")

    for reservation in reservations:
        if is_reservation_active(reservation, now):
            reserved_quantity += to_quantity(
                reservation.get("quantity")
            )

    transferable_quantity = max(
        Decimal("0"),
        eligible_quantity - reserved_quantity,
    )

    return {
        "batch_id": batch.get("id"),
        "physical_quantity": physical_quantity,
        "eligible_quantity": eligible_quantity,
        "reserved_quantity": reserved_quantity,
        "transferable_quantity": transferable_quantity,
        "is_eligible": eligible,
        "expiry_date": expiry_date,
        "status": batch_status,
    }


def calculate_inventory_totals(
    batches: list[dict],
    reservations: list[dict],
    today: date | None = None,
    now: datetime | None = None,
) -> dict:
    """Aggregate inventory availability across multiple batches."""
    reservations_by_batch = defaultdict(list)

    for reservation in reservations:
        batch_id = reservation.get("batch_id")

        if batch_id:
            reservations_by_batch[batch_id].append(reservation)

    batch_results = []

    totals = {
        "physical_quantity": Decimal("0"),
        "eligible_quantity": Decimal("0"),
        "reserved_quantity": Decimal("0"),
        "transferable_quantity": Decimal("0"),
    }

    for batch in batches:
        batch_id = batch.get("id")

        result = calculate_batch_availability(
            batch=batch,
            reservations=reservations_by_batch.get(batch_id, []),
            today=today,
            now=now,
        )

        batch_results.append(result)

        for field in totals:
            totals[field] += result[field]

    return {
        **totals,
        "batch_count": len(batch_results),
        "batches": batch_results,
    }
