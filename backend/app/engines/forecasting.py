
from __future__ import annotations

import math
from statistics import mean
from typing import Callable, Sequence


MIN_HISTORY_FOR_SELECTION = 7
MIN_TRAIN_SIZE = 3
DEFAULT_WINDOW = 7


def clean_values(values: Sequence[float]) -> list[float]:
    """Convert consumption values to finite, non-negative numbers."""
    result = []

    for value in values:
        try:
            number = float(value)
        except (TypeError, ValueError):
            number = 0.0

        if not math.isfinite(number):
            number = 0.0

        result.append(max(0.0, number))

    return result


def moving_average(
    values: Sequence[float],
    window: int = DEFAULT_WINDOW,
) -> float:
    clean = clean_values(values)
    recent = clean[-max(1, window):]

    return mean(recent) if recent else 0.0


def weighted_moving_average(
    values: Sequence[float],
    window: int = DEFAULT_WINDOW,
) -> float:
    clean = clean_values(values)
    recent = clean[-max(1, window):]

    if not recent:
        return 0.0

    weights = list(range(1, len(recent) + 1))

    return sum(
        value * weight
        for value, weight in zip(recent, weights)
    ) / sum(weights)


def exponential_smoothing(
    values: Sequence[float],
    alpha: float = 0.3,
) -> float:
    if not 0 < alpha <= 1:
        raise ValueError("alpha must be in (0, 1]")

    clean = clean_values(values)

    if not clean:
        return 0.0

    estimate = clean[0]

    for value in clean[1:]:
        estimate = (
            alpha * value
            + (1 - alpha) * estimate
        )

    return estimate


def inventory_metrics(
    on_hand: int,
    daily_demand: float,
    lead_days: int = 0,
    safety_days: int = 0,
) -> dict:
    adc = max(0.0, daily_demand)

    dts = on_hand / adc if adc > 0 else math.inf

    reorder_point = math.ceil(
        adc * max(0, lead_days + safety_days)
    )

    return {
        "adc": round(adc, 3),
        "days_to_stockout": (
            None if math.isinf(dts) else round(dts, 2)
        ),
        "reorder_point": reorder_point,
        "stockout_risk": (
            "critical" if on_hand <= 0
            else "high" if dts <= 3
            else "medium" if dts <= 7
            else "low"
        ),
    }


def get_models() -> dict[str, Callable[[Sequence[float]], float]]:
    """Return the forecasting candidates."""
    return {
        "moving_average": moving_average,
        "weighted_moving_average": weighted_moving_average,
        "exponential_smoothing": exponential_smoothing,
    }


def calculate_error_metrics(
    actual: Sequence[float],
    predicted: Sequence[float],
) -> dict:
    """Calculate MAE, RMSE and WAPE."""
    if not actual or len(actual) != len(predicted):
        raise ValueError("Actual and predicted values must have equal non-zero lengths")

    errors = [
        float(a) - float(p)
        for a, p in zip(actual, predicted)
    ]

    absolute_errors = [abs(error) for error in errors]

    mae = mean(absolute_errors)

    rmse = math.sqrt(
        mean(error ** 2 for error in errors)
    )

    actual_total = sum(abs(float(value)) for value in actual)

    wape = (
        sum(absolute_errors) / actual_total * 100
        if actual_total > 0
        else None
    )

    return {
        "mae": round(mae, 4),
        "rmse": round(rmse, 4),
        "wape": round(wape, 2) if wape is not None else None,
        "samples": len(actual),
    }


def evaluate_model(
    values: Sequence[float],
    predictor: Callable[[Sequence[float]], float],
    min_train_size: int = MIN_TRAIN_SIZE,
) -> dict:
    """Evaluate a model using chronological rolling-origin validation."""
    actual = []
    predicted = []

    for index in range(min_train_size, len(values)):
        history = values[:index]

        prediction = max(0.0, predictor(history))

        predicted.append(prediction)
        actual.append(values[index])

    if not actual:
        return {
            "mae": None,
            "rmse": None,
            "wape": None,
            "samples": 0,
        }

    return calculate_error_metrics(actual, predicted)


def select_best_model(
    values: Sequence[float],
) -> tuple[str, Callable[[Sequence[float]], float], dict]:
    """Select the best candidate using chronological WAPE."""
    models = get_models()
    results = {}

    for name, predictor in models.items():
        results[name] = evaluate_model(values, predictor)

    valid = {
        name: metrics
        for name, metrics in results.items()
        if metrics["wape"] is not None
    }

    if not valid:
        return (
            "weighted_moving_average",
            weighted_moving_average,
            results,
        )

    # Prefer WMA in a tie to preserve the existing baseline behavior.
    priority = {
        "weighted_moving_average": 0,
        "exponential_smoothing": 1,
        "moving_average": 2,
    }

    best_name = min(
        valid,
        key=lambda name: (
            valid[name]["wape"],
            priority[name],
        ),
    )

    return best_name, models[best_name], results


def forecast(
    values: Sequence[float],
    horizon_days: int = 14,
) -> dict:
    if (
        not isinstance(horizon_days, int)
        or isinstance(horizon_days, bool)
        or not 1 <= horizon_days <= 90
    ):
        raise ValueError("horizon_days must be between 1 and 90")

    history = clean_values(values)

    if not history:
        return {
            "model_name": "weighted_moving_average_baseline",
            "horizon_days": horizon_days,
            "daily_prediction": 0,
            "predicted_demand": 0,
            "lower_bound": 0,
            "upper_bound": 0,
            "model_metrics": {},
            "validation_method": "insufficient_history",
            "history_points": 0,
            "note": "No historical consumption data available.",
        }

    if len(history) >= MIN_HISTORY_FOR_SELECTION:
        model_name, predictor, model_metrics = select_best_model(history)

        prediction = max(0.0, predictor(history))

        selected_metrics = model_metrics[model_name]
        rmse = selected_metrics["rmse"] or 0.0

        uncertainty = rmse * math.sqrt(horizon_days)

        validation_method = "rolling_origin_chronological"
        response_model_name = model_name

        note = (
            "Model selected using chronological historical validation. "
            "Forecast uncertainty is estimated from validation errors."
        )

    else:
        prediction = weighted_moving_average(history)

        uncertainty = max(1.0, prediction * 0.25)

        model_metrics = {}
        validation_method = "insufficient_history"
        response_model_name = "weighted_moving_average_baseline"

        note = (
            "Insufficient history for reliable model comparison. "
            "Using weighted moving average baseline."
        )

    predicted_demand = prediction * horizon_days
    total_uncertainty = uncertainty * horizon_days

    return {
        "model_name": response_model_name,
        "horizon_days": horizon_days,
        "daily_prediction": round(prediction, 3),
        "predicted_demand": round(predicted_demand, 2),
        "lower_bound": round(
            max(0.0, predicted_demand - total_uncertainty),
            2,
        ),
        "upper_bound": round(
            predicted_demand + total_uncertainty,
            2,
        ),
        "model_metrics": model_metrics,
        "validation_method": validation_method,
        "history_points": len(history),
        "note": note,
    }
