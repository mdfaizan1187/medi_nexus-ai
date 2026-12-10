
from fastapi import exception_handlers
import math
from decimal import Decimal, InvalidOperation


def to_quantity(value) -> Decimal:
    """Convert input into a finite, non-negative Decimal."""
    try:
        quantity = Decimal(str(value))
    except (InvalidOperation, ValueError, TypeError):
        raise ValueError("Quantity must be a valid number")

    if not quantity.is_finite():
        raise ValueError("Quantity must be finite")

    return max(Decimal("0"), quantity)


def calculate_inventory_position(
    on_hand,
    reserved,
    incoming,
) -> Decimal:
    """Calculate usable inventory position."""
    return (
        to_quantity(on_hand)
        - to_quantity(reserved)
        + to_quantity(incoming)
    )


def calculate_target_stock(
    daily_demand,
    lead_days: int,
    review_days: int,
    safety_days: int,
) -> int:
    """Calculate target stock using demand coverage."""
    demand = to_quantity(daily_demand)
    coverage_days = max(0, lead_days + review_days + safety_days)

    return math.ceil(demand * coverage_days)


def calculate_reorder_point(
    daily_demand,
    lead_days: int,
    safety_days: int,
) -> int:
    """Calculate the reorder threshold."""
    demand = to_quantity(daily_demand)
    coverage_days = max(0, lead_days + safety_days)

    return math.ceil(demand * coverage_days)


def calculate_procurement(
    on_hand,
    reserved,
    incoming,
    daily_demand,
    lead_days: int,
    review_days: int = 7,
    safety_days: int = 3,
) -> dict:
    """Generate a procurement recommendation."""
    lead_days = max(0, lead_days)
    review_days = max(0, review_days)
    safety_days = max(0, safety_days)
    inventory_position = calculate_inventory_position(
        on_hand, reserved, incoming
    )

    target = calculate_target_stock(
        daily_demand, lead_days, review_days, safety_days
    )

    reorder_point = calculate_reorder_point(
        daily_demand, lead_days, safety_days
    )

    quantity = max(
        Decimal("0"),
        Decimal(target) - inventory_position,
    )

    return {
        "inventory_position": inventory_position,
        "reorder_point": reorder_point,
        "target_stock": target,
        "recommended_order_quantity": math.ceil(quantity),
        "recommendation": (
            "order"
            if inventory_position <= reorder_point and quantity > 0
            else "monitor"
        ),
    }
