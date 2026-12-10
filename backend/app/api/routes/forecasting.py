
from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query

from app.core.permissions import get_current_profile, assert_facility_access
from app.services.repository import Repository
from app.engines.forecasting import forecast, inventory_metrics
from app.services.inventory import list_batches


router = APIRouter(prefix="/forecasting", tags=["Forecasting"])


def get_consumption_history(
    facility_id: str,
    medicine_id: str,
    limit: int,
) -> list[dict]:
    """Fetch the most recent consumption records in chronological order."""
    rows = Repository("daily_consumption").list(
        {
            "facility_id": facility_id,
            "medicine_id": medicine_id,
        },
        limit=limit,
        order_by="consumption_date",
        descending=True,
    )

    return list(reversed(rows))


def is_unexpired_batch(batch: dict) -> bool:
    """Check whether an inventory batch has not expired."""
    expiry_date = batch.get("expiry_date")

    if not expiry_date:
        return True

    expiry = date.fromisoformat(str(expiry_date)[:10])
    return expiry >= date.today()


def calculate_usable_stock(batches: list[dict]) -> int:
    """Calculate active, unexpired inventory quantities."""
    return sum(
        int(batch.get("quantity_available") or 0)
        for batch in batches
        if batch.get("status") == "available"
        and is_unexpired_batch(batch)
    )


@router.get("/predict")
def predict(
    facility_id: str,
    medicine_id: str,
    horizon_days: int = Query(default=14, ge=1, le=90),
    profile: dict = Depends(get_current_profile),
):
    assert_facility_access(profile, facility_id)

    rows = get_consumption_history(
        facility_id,
        medicine_id,
        limit=365,
    )

    values = [
        int(row.get("quantity_consumed") or 0)
        for row in rows
    ]

    if not values:
        raise HTTPException(
            status_code=404,
            detail="No consumption history found",
        )

    return forecast(values, horizon_days)


@router.get("/metrics")
def metrics(
    facility_id: str,
    medicine_id: str,
    lead_days: int = Query(default=7, ge=0, le=365),
    profile: dict = Depends(get_current_profile),
):
    assert_facility_access(profile, facility_id)

    batches = list_batches(
        profile=profile,
        facility_id=facility_id,
        medicine_id=medicine_id,
    )

    usable_stock = sum(
        float(batch.get("eligible_quantity") or 0)
        for batch in batches
    )

    rows = get_consumption_history(
        facility_id,
        medicine_id,
        limit=30,
    )

    demand_values = [
        int(row.get("quantity_consumed") or 0)
        for row in rows
    ]

    average_daily_consumption = (
        sum(demand_values) / len(demand_values)
        if demand_values
        else 0
    )

    return inventory_metrics(
        usable_stock,
        average_daily_consumption,
        lead_days,
    )
