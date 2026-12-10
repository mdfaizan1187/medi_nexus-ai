
import numpy as np


def validate_positive_integer(value: int, field_name: str) -> None:
    """Ensure a configuration value is a positive integer."""
    if not isinstance(value, int) or isinstance(value, bool) or value < 1:
        raise ValueError(f"{field_name} must be a positive integer")


def validate_non_negative_number(value: float, field_name: str) -> float:
    """Convert a numeric input and reject negative or non-finite values."""
    number = float(value)

    if not np.isfinite(number) or number < 0:
        raise ValueError(f"{field_name} must be a finite non-negative number")

    return number


def empty_forecast(horizon_days: int) -> dict:
    """Return a zero-demand forecast when no history exists."""
    return {
        "model_name": "moving_average",
        "average_daily_demand": 0.0,
        "predicted_demand": 0.0,
        "lower_bound": 0.0,
        "upper_bound": 0.0,
        "horizon_days": horizon_days,
    }


def moving_average_forecast(
    history: list[dict],
    horizon_days: int = 30,
    window: int = 30,
) -> dict:
    """Generate a moving-average demand forecast."""
    validate_positive_integer(horizon_days, "horizon_days")
    validate_positive_integer(window, "window")

    values = [
        max(0.0, float(row.get("quantity_consumed") or 0))
        for row in history
    ]

    if not values:
        return empty_forecast(horizon_days)

    recent = values[-window:]

    average_daily_demand = float(np.mean(recent))
    standard_deviation = float(np.std(recent))

    predicted_demand = average_daily_demand * horizon_days
    uncertainty = 1.96 * standard_deviation * (horizon_days ** 0.5)

    return {
        "model_name": "moving_average",
        "average_daily_demand": round(average_daily_demand, 3),
        "predicted_demand": round(predicted_demand, 2),
        "lower_bound": round(max(0, predicted_demand - uncertainty), 2),
        "upper_bound": round(predicted_demand + uncertainty, 2),
        "horizon_days": horizon_days,
    }


def calculate_stock_metrics(
    usable_stock: float,
    daily_demand: float,
    lead_days: int,
    safety_days: int = 7,
) -> dict:
    """Calculate stockout risk and reorder point."""
    stock = validate_non_negative_number(usable_stock, "usable_stock")
    demand = validate_non_negative_number(daily_demand, "daily_demand")

    validate_non_negative_number(lead_days, "lead_days")
    validate_non_negative_number(safety_days, "safety_days")

    days_to_stockout = stock / demand if demand > 0 else None
    reorder_point = demand * (lead_days + safety_days)

    if days_to_stockout is None:
        risk = "low"
    elif days_to_stockout <= 3:
        risk = "critical"
    elif days_to_stockout <= 7:
        risk = "high"
    elif days_to_stockout <= 14:
        risk = "medium"
    else:
        risk = "low"

    return {
        "average_daily_consumption": round(demand, 3),
        "days_to_stockout": (
            round(days_to_stockout, 2)
            if days_to_stockout is not None
            else None
        ),
        "reorder_point": round(reorder_point, 2),
        "stockout_risk": risk,
    }
