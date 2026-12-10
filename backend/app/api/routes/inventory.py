
from fastapi import APIRouter, Depends

from app.schemas.inventory import (
    BatchCreate,
    StockAdjustmentCreate,
)
from app.core.permissions import (
    get_current_profile,
    require_roles,
    INVENTORY_OFFICER,
    FACILITY_MANAGER,
    NETWORK_ADMIN,
)
from app.core.demo import safe_rows
from app.core.serialization import serialize_quantity_rows
from app.services.inventory import (
    list_batches,
    inventory_summary,
    create_batch,
    adjust_stock,
)


SAFE_BATCH_FIELDS = {
    "id",
    "facility_id",
    "medicine_id",
    "batch_number",
    "expiry_date",
    "quantity_received",
    "quantity_available",
    "eligible_quantity",
    "reserved_quantity",
    "transferable_quantity",
    "is_eligible",
    "status",
    "created_at",
}

BATCH_QUANTITY_FIELDS = {
    "quantity_received",
    "quantity_available",
    "eligible_quantity",
    "reserved_quantity",
    "transferable_quantity",
}

SUMMARY_QUANTITY_FIELDS = {
    "quantity_available",
    "eligible_quantity",
    "reserved_quantity",
    "transferable_quantity",
}

router = APIRouter(prefix="/inventory", tags=["Inventory"])


@router.get("/batches")
def batches(
    facility_id: str,
    medicine_id: str | None = None,
    profile: dict = Depends(get_current_profile),
):
    rows = list_batches(profile, facility_id, medicine_id)

    rows = serialize_quantity_rows(rows, BATCH_QUANTITY_FIELDS)

    return (
        safe_rows(rows, SAFE_BATCH_FIELDS)
        if profile["role"] == "demo_viewer"
        else rows
    )


@router.get("/summary")
def summary(
    facility_id: str,
    profile: dict = Depends(get_current_profile),
):
    rows = inventory_summary(profile, facility_id)

    return serialize_quantity_rows(
        rows,
        SUMMARY_QUANTITY_FIELDS,
    )


@router.post("/batches")
def add_batch(
    payload: BatchCreate,
    profile: dict = Depends(
        require_roles(
            INVENTORY_OFFICER,
            FACILITY_MANAGER,
            NETWORK_ADMIN,
        )
    ),
):
    result = create_batch(profile, payload.model_dump())

    return serialize_quantity_rows(
        [result],
        BATCH_QUANTITY_FIELDS,
    )[0]

@router.post("/adjustments")
def adjust_inventory(
    payload: StockAdjustmentCreate,
    profile: dict = Depends(
        require_roles(
            INVENTORY_OFFICER,
            FACILITY_MANAGER,
            NETWORK_ADMIN,
        )
    ),
):
    return adjust_stock(profile, payload.model_dump())
    return serialize_quantity_rows(
        [result],
        BATCH_QUANTITY_FIELDS,
    )[0]