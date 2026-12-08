from __future__ import annotations
import math
from statistics import mean
from typing import Sequence

def moving_average(values: Sequence[float], window: int = 7) -> float:
    clean = [max(0.0, float(v)) for v in values[-max(1, window):]]
    return mean(clean) if clean else 0.0

def weighted_moving_average(values: Sequence[float], window: int = 7) -> float:
    clean = [max(0.0, float(v)) for v in values[-max(1, window):]]
    if not clean:
        return 0.0
    weights = list(range(1, len(clean) + 1))
    return sum(v*w for v, w in zip(clean, weights)) / sum(weights)

def exponential_smoothing(values: Sequence[float], alpha: float = 0.3) -> float:
    if not 0 < alpha <= 1:
        raise ValueError("alpha must be in (0, 1]")
    if not values:
        return 0.0
    estimate = max(0.0, float(values[0]))
    for value in values[1:]:
        estimate = alpha * max(0.0, float(value)) + (1-alpha) * estimate
    return estimate

def inventory_metrics(on_hand: int, daily_demand: float, lead_days: int = 0, safety_days: int = 0) -> dict:
    adc = max(0.0, daily_demand)
    dts = (on_hand / adc) if adc > 0 else math.inf
    rop = math.ceil(adc * max(0, lead_days + safety_days))
    return {
        "adc": round(adc, 3),
        "days_to_stockout": None if math.isinf(dts) else round(dts, 2),
        "reorder_point": rop,
        "stockout_risk": "critical" if on_hand <= 0 else "high" if dts <= 3 else "medium" if dts <= 7 else "low",
    }

def forecast(values: Sequence[float], horizon_days: int = 14) -> dict:
    if horizon_days < 1 or horizon_days > 90:
        raise ValueError("horizon_days must be between 1 and 90")
    prediction = weighted_moving_average(values)
    uncertainty = max(1.0, prediction * 0.25)
    return {
        "model_name": "weighted_moving_average_baseline",
        "horizon_days": horizon_days,
        "daily_prediction": round(prediction, 3),
        "predicted_demand": round(prediction * horizon_days, 2),
        "lower_bound": round(max(0, prediction-uncertainty) * horizon_days, 2),
        "upper_bound": round((prediction+uncertainty) * horizon_days, 2),
        "note": "Baseline forecast; evaluate chronologically before operational use.",
    }
