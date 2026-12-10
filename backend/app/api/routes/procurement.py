
from datetime import datetime, timedelta, timezone
from decimal import Decimal

from fastapi import APIRouter, Depends, Query

from app.core.permissions import get_current_profile, assert_facility_access
from app.db.supabase import get_supabase_client
from app.engines.procurement import calculate_procurement
from app.services.inventory import list_batches
from app.core.serialization import serialize_quantity_fields

router = APIRouter(
    prefix="/procurement",
    tags=["Procurement Intelligence"],
)

OPEN_ORDER_STATUSES = [
    "submitted",
    "confirmed",
    "partially_received",
]

CONSUMPTION_WINDOW_DAYS = 30
QUERY_PAGE_SIZE = 500
QUERY_BATCH_SIZE = 100


def _decimal(value) -> Decimal:
    """Safely convert a database quantity to Decimal."""
    return Decimal(str(value or 0))


def _chunks(values: list[str], size: int = QUERY_BATCH_SIZE):
    """Split large ID lists into manageable query groups."""
    for index in range(0, len(values), size):
        yield values[index:index + size]


def _fetch_open_purchase_orders(facility_id: str) -> list[dict]:
    """Fetch all purchase orders that may still have incoming stock."""
    client = get_supabase_client()
    rows = []
    offset = 0

    while True:
        response = (
            client.table("purchase_orders")
            .select("id,status,expected_delivery")
            .eq("facility_id", facility_id)
            .in_("status", OPEN_ORDER_STATUSES)
            .range(offset, offset + QUERY_PAGE_SIZE - 1)
            .execute()
        )

        page = response.data or []
        rows.extend(page)

        if len(page) < QUERY_PAGE_SIZE:
            break

        offset += QUERY_PAGE_SIZE

    return rows


def _calculate_incoming_quantity(
    facility_id: str,
    medicine_id: str,
) -> Decimal:
    """Calculate outstanding quantities from open purchase orders."""
    orders = _fetch_open_purchase_orders(facility_id)

    order_ids = [
        order["id"]
        for order in orders
        if order.get("id")
    ]

    if not order_ids:
        return Decimal("0")

    client = get_supabase_client()
    incoming = Decimal("0")

    for order_group in _chunks(order_ids):
        offset = 0

        while True:
            response = (
                client.table("purchase_order_items")
                .select("quantity_ordered,quantity_received")
                .in_("purchase_order_id", order_group)
                .eq("medicine_id", medicine_id)
                .range(offset, offset + QUERY_PAGE_SIZE - 1)
                .execute()
            )

            items = response.data or []

            for item in items:
                ordered = _decimal(item.get("quantity_ordered"))
                received = _decimal(item.get("quantity_received"))

                incoming += max(
                    Decimal("0"),
                    ordered - received,
                )

            if len(items) < QUERY_PAGE_SIZE:
                break

            offset += QUERY_PAGE_SIZE

    return incoming


def _calculate_eligible_stock(batches: list[dict]) -> tuple[Decimal, Decimal]:
    """
    Calculate eligible physical stock and reservations against that stock.

    Reservations on expired or unavailable batches must not artificially
    reduce the eligible stock of other batches.
    """
    on_hand = Decimal("0")
    reserved = Decimal("0")

    for batch in batches:
        eligible = _decimal(batch.get("eligible_quantity"))
        transferable = _decimal(batch.get("transferable_quantity"))

        on_hand += eligible
        reserved += max(
            Decimal("0"),
            eligible - transferable,
        )

    return on_hand, reserved


def _fetch_consumption_records(
    facility_id: str,
    medicine_id: str,
    start_date,
    end_date,
) -> list[dict]:
    """Fetch actual consumption records within the date window."""
    client = get_supabase_client()
    rows = []
    offset = 0

    while True:
        response = (
            client.table("daily_consumption")
            .select("quantity_consumed,consumption_date,source")
            .eq("facility_id", facility_id)
            .eq("medicine_id", medicine_id)
            .gte("consumption_date", start_date.isoformat())
            .lte("consumption_date", end_date.isoformat())
            .neq("source", "simulated")
            .range(offset, offset + QUERY_PAGE_SIZE - 1)
            .execute()
        )

        page = response.data or []
        rows.extend(page)

        if len(page) < QUERY_PAGE_SIZE:
            break

        offset += QUERY_PAGE_SIZE

    return rows


def _calculate_daily_demand(
    facility_id: str,
    medicine_id: str,
    today,
) -> tuple[Decimal, int]:
    """Calculate average daily consumption over 30 calendar days."""
    start_date = today - timedelta(days=CONSUMPTION_WINDOW_DAYS - 1)

    records = _fetch_consumption_records(
        facility_id,
        medicine_id,
        start_date,
        today,
    )

    total_consumption = sum(
        (
            _decimal(record.get("quantity_consumed"))
            for record in records
        ),
        Decimal("0"),
    )

    daily_demand = (
        total_consumption / Decimal(CONSUMPTION_WINDOW_DAYS)
    )

    return daily_demand, len(records)


@router.get("/recommendation")
def recommendation(
    facility_id: str,
    medicine_id: str,
    lead_days: int = Query(default=7, ge=0),
    profile: dict = Depends(get_current_profile),
):
    """Generate reservation-aware and incoming-stock-aware procurement advice."""
    assert_facility_access(profile, facility_id)

    today = datetime.now(timezone.utc).date()

    batches = list_batches(
        profile=profile,
        facility_id=facility_id,
        medicine_id=medicine_id,
    )

    on_hand, reserved = _calculate_eligible_stock(batches)

    incoming = _calculate_incoming_quantity(
        facility_id,
        medicine_id,
    )

    daily_demand, consumption_records = _calculate_daily_demand(
        facility_id,
        medicine_id,
        today,
    )

    result = calculate_procurement(
        on_hand=on_hand,
        reserved=reserved,
        incoming=incoming,
        daily_demand=daily_demand,
        lead_days=lead_days,
    )

    response = {
        **result,
        "facility_id": facility_id,
        "medicine_id": medicine_id,
        "on_hand": on_hand,
        "reserved": reserved,
        "incoming": incoming,
        "daily_demand": daily_demand,
        "consumption_window_days": CONSUMPTION_WINDOW_DAYS,
        "consumption_records": consumption_records,
    }

    return serialize_quantity_fields(
        response,
        {
            "inventory_position",
            "on_hand",
            "reserved",
            "incoming",
            "daily_demand",
        },
    )
