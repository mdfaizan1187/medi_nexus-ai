from collections import defaultdict
from datetime import date, timedelta
import numpy as np

def moving_average_forecast(history: list[dict], horizon_days: int = 30, window: int = 30) -> dict:
    values = [max(0.0, float(row.get("quantity_consumed") or 0)) for row in history]
    if not values:
        return {"model_name": "moving_average", "average_daily_demand": 0.0,
                "predicted_demand": 0.0, "lower_bound": 0.0, "upper_bound": 0.0,
                "horizon_days": horizon_days}
    recent = values[-window:]
    adc = float(np.mean(recent))
    std = float(np.std(recent))
    prediction = adc * horizon_days
    uncertainty = 1.96 * std * (horizon_days ** 0.5)
    return {"model_name": "moving_average", "average_daily_demand": round(adc, 3),
            "predicted_demand": round(prediction, 2),
            "lower_bound": round(max(0, prediction - uncertainty), 2),
            "upper_bound": round(prediction + uncertainty, 2),
            "horizon_days": horizon_days}

def calculate_stock_metrics(usable_stock: float, daily_demand: float, lead_days: int,
                            safety_days: int = 7) -> dict:
    adc = max(0.0, float(daily_demand))
    dts = usable_stock / adc if adc else None
    rop = adc * max(0, lead_days + safety_days)
    return {"average_daily_consumption": round(adc, 3),
            "days_to_stockout": round(dts, 2) if dts is not None else None,
            "reorder_point": round(rop, 2),
            "stockout_risk": "critical" if dts is not None and dts <= 3 else
                             "high" if dts is not None and dts <= 7 else
                             "medium" if dts is not None and dts <= 14 else "low"}
