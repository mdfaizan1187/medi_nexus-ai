
from decimal import Decimal
from datetime import date, timedelta, datetime, timezone

import pytest

from app.engines.forecasting import (
    moving_average,
    weighted_moving_average,
    exponential_smoothing,
    inventory_metrics,
    forecast,
)
from app.engines.inventory import (
    calculate_batch_availability,
    calculate_inventory_totals,
)
from app.engines.expiry import (
    classify_expiry,
    expiry_assessment,
    fefo_sort,
)
from app.engines.procurement import calculate_procurement
from app.engines.redistribution import (
    FacilityNeed,
    FacilitySurplus,
    greedy_redistribution,
)
from app.engines.decision import build_decision_summary


# ============================================================
# FORECASTING ENGINE
# ============================================================

def test_moving_average():
    assert moving_average([1, 2, 3], 3) == 2


def test_moving_average_empty():
    assert moving_average([]) == 0


def test_moving_average_window():
    assert moving_average([1, 2, 3, 4, 5], 2) == 4.5


def test_moving_average_negative_values():
    assert moving_average([-5, 10, 20], 3) == 10


def test_moving_average_zero_window():
    assert moving_average([2, 8], 0) == 8


def test_weighted_average():
    assert weighted_moving_average([1, 2, 3]) > 2


def test_weighted_average_empty():
    assert weighted_moving_average([]) == 0


def test_weighted_average_recent_values_have_more_weight():
    result = weighted_moving_average([1, 2, 3])
    assert result == pytest.approx(14 / 6)


def test_weighted_average_negative_values():
    assert weighted_moving_average([-10, 10]) == pytest.approx(20 / 3)


def test_exponential_smoothing():
    result = exponential_smoothing([10, 20], alpha=0.5)
    assert result == pytest.approx(15)


def test_exponential_smoothing_empty():
    assert exponential_smoothing([]) == 0


def test_exponential_smoothing_invalid_alpha():
    with pytest.raises(ValueError):
        exponential_smoothing([10, 20], alpha=0)


def test_exponential_smoothing_alpha_above_one():
    with pytest.raises(ValueError):
        exponential_smoothing([10, 20], alpha=1.5)


def test_inventory_metrics():
    result = inventory_metrics(10, 5, 2)
    assert result["days_to_stockout"] == 2
    assert result["reorder_point"] == 10


@pytest.mark.parametrize(
    ("on_hand", "demand", "expected_risk"),
    [
        (0, 5, "critical"),
        (2, 1, "high"),
        (5, 1, "medium"),
        (10, 1, "low"),
    ],
)
def test_inventory_stockout_risk(on_hand, demand, expected_risk):
    result = inventory_metrics(on_hand, demand)
    assert result["stockout_risk"] == expected_risk


def test_inventory_zero_demand():
    result = inventory_metrics(100, 0)
    assert result["days_to_stockout"] is None
    assert result["reorder_point"] == 0


def test_inventory_negative_demand():
    result = inventory_metrics(100, -5)
    assert result["adc"] == 0
    assert result["reorder_point"] == 0


def test_inventory_safety_stock():
    result = inventory_metrics(100, 5, lead_days=4, safety_days=2)
    assert result["reorder_point"] == 30


def test_forecast():
    result = forecast([10, 20, 30], horizon_days=14)

    assert result["horizon_days"] == 14
    assert result["daily_prediction"] > 0
    assert result["predicted_demand"] > 0
    assert result["lower_bound"] <= result["predicted_demand"]
    assert result["upper_bound"] >= result["predicted_demand"]


def test_forecast_empty_history():
    result = forecast([], horizon_days=7)

    assert result["daily_prediction"] == 0
    assert result["predicted_demand"] == 0
    assert result["lower_bound"] == 0


@pytest.mark.parametrize("horizon", [0, -1, 91, 100])
def test_forecast_invalid_horizon(horizon):
    with pytest.raises(ValueError):
        forecast([10, 20], horizon_days=horizon)


# ============================================================
# EXPIRY ENGINE
# ============================================================

TODAY = date(2026, 12, 10)


@pytest.mark.parametrize(
    ("days", "expected"),
    [
        (-1, "expired"),
        (0, "critical"),
        (10, "critical"),
        (30, "critical"),
        (31, "high"),
        (90, "high"),
        (91, "medium"),
        (180, "medium"),
        (181, "low"),
    ],
)
def test_expiry_classification(days, expected):
    expiry_date = TODAY + timedelta(days=days)
    assert classify_expiry(expiry_date, TODAY) == expected


def test_expiry_assessment_with_string_date():
    batch = {
        "id": "B001",
        "expiry_date": (TODAY + timedelta(days=10)).isoformat(),
        "quantity_available": 100,
    }

    result = expiry_assessment(
        batch,
        expected_daily_demand=2,
        today=TODAY,
    )

    assert result["batch_id"] == "B001"
    assert result["days_to_expiry"] == 10
    assert result["risk_level"] == "critical"
    assert result["expected_wastage_quantity"] == 80


def test_expiry_assessment_no_expected_wastage():
    batch = {
        "id": "B002",
        "expiry_date": (TODAY + timedelta(days=30)).isoformat(),
        "quantity_available": 50,
    }

    result = expiry_assessment(
        batch,
        expected_daily_demand=5,
        today=TODAY,
    )

    assert result["expected_wastage_quantity"] == 0


def test_expiry_assessment_expired_batch():
    batch = {
        "id": "B003",
        "expiry_date": (TODAY - timedelta(days=5)).isoformat(),
        "quantity_available": 100,
    }

    result = expiry_assessment(batch, 5, TODAY)

    assert result["risk_level"] == "expired"
    assert result["days_to_expiry"] == -5
    assert result["expected_wastage_quantity"] == 100


def test_expiry_assessment_negative_demand():
    batch = {
        "id": "B004",
        "expiry_date": (TODAY + timedelta(days=10)).isoformat(),
        "quantity_available": 100,
    }

    result = expiry_assessment(batch, -5, TODAY)
    assert result["expected_wastage_quantity"] == 100


def test_expiry_assessment_missing_quantity():
    batch = {
        "id": "B005",
        "expiry_date": (TODAY + timedelta(days=10)).isoformat(),
    }

    result = expiry_assessment(batch, 0, TODAY)
    assert result["expected_wastage_quantity"] == 0


def test_fefo_sort():
    rows = [
        {"expiry_date": "2027-02-01"},
        {"expiry_date": "2027-01-01"},
    ]

    assert fefo_sort(rows)[0]["expiry_date"] == "2027-01-01"


def test_fefo_sort_empty():
    assert fefo_sort([]) == []


def test_fefo_sort_missing_expiry():
    rows = [
        {"expiry_date": "2027-02-01"},
        {"id": "B002"},
        {"expiry_date": "2027-01-01"},
    ]

    result = fefo_sort(rows)

    assert result[0]["expiry_date"] == "2027-01-01"
    assert result[-1]["id"] == "B002"


# ============================================================
# PROCUREMENT ENGINE
# ============================================================

def test_procurement():
    result = calculate_procurement(10, 0, 0, 2, 5)
    assert result["recommended_order_quantity"] >= 0


def test_procurement_recommend_order():
    result = calculate_procurement(
        on_hand=5,
        reserved=0,
        incoming=0,
        daily_demand=2,
        lead_days=3,
        review_days=7,
        safety_days=3,
    )

    assert result["recommendation"] == "order"
    assert result["recommended_order_quantity"] == 21


def test_procurement_sufficient_stock():
    result = calculate_procurement(
        on_hand=100,
        reserved=0,
        incoming=0,
        daily_demand=2,
        lead_days=3,
    )

    assert result["recommendation"] == "monitor"
    assert result["recommended_order_quantity"] == 0


def test_procurement_incoming_stock():
    result = calculate_procurement(
        on_hand=10,
        reserved=0,
        incoming=100,
        daily_demand=5,
        lead_days=5,
    )

    assert result["inventory_position"] == 110
    assert result["recommendation"] == "monitor"


def test_procurement_reserved_stock():
    result = calculate_procurement(
        on_hand=100,
        reserved=80,
        incoming=0,
        daily_demand=5,
        lead_days=5,
    )

    assert result["inventory_position"] == 20


def test_procurement_negative_inputs():
    result = calculate_procurement(
        on_hand=-10,
        reserved=-5,
        incoming=-2,
        daily_demand=-5,
        lead_days=-3,
    )

    assert result["inventory_position"] == 0
    assert result["recommended_order_quantity"] == 0


def test_procurement_zero_demand():
    result = calculate_procurement(10, 0, 0, 0, 5)

    assert result["target_stock"] == 0
    assert result["recommended_order_quantity"] == 0

def test_procurement_fractional_quantities():
    result = calculate_procurement(
        on_hand="5.500",
        reserved="2.250",
        incoming="1.125",
        daily_demand="1.250",
        lead_days=2,
        review_days=7,
        safety_days=3,
    )

    assert result["inventory_position"] == Decimal("4.375")
    assert result["target_stock"] == 15
    assert result["reorder_point"] == 7
    assert result["recommended_order_quantity"] == 11
    assert result["recommendation"] == "order"


def test_procurement_reservations_exceed_physical_stock():
    result = calculate_procurement(
        on_hand=10,
        reserved=15,
        incoming=0,
        daily_demand=2,
        lead_days=5,
    )

    assert result["inventory_position"] == -5
    assert result["recommended_order_quantity"] > 0
    assert result["recommendation"] == "order"


def test_procurement_fractional_order_rounds_up():
    result = calculate_procurement(
        on_hand="5.5",
        reserved="0",
        incoming="0",
        daily_demand="1.5",
        lead_days=2,
        review_days=0,
        safety_days=0,
    )

    assert result["target_stock"] == 3
    assert result["recommended_order_quantity"] == 0


def test_procurement_negative_days_are_clamped():
    result = calculate_procurement(
        on_hand=10,
        reserved=0,
        incoming=0,
        daily_demand=2,
        lead_days=-5,
        review_days=-3,
        safety_days=-2,
    )

    assert result["target_stock"] == 0
    assert result["reorder_point"] == 0


@pytest.mark.parametrize(
    "invalid_quantity",
    ["NaN", "Infinity", "-Infinity", "not-a-number"],
)
def test_procurement_rejects_invalid_demand(invalid_quantity):
    with pytest.raises(ValueError):
        calculate_procurement(
            on_hand=10,
            reserved=0,
            incoming=0,
            daily_demand=invalid_quantity,
            lead_days=5,
        )


def test_procurement_rejects_infinite_inventory():
    with pytest.raises(ValueError):
        calculate_procurement(
            on_hand="Infinity",
            reserved=0,
            incoming=0,
            daily_demand=2,
            lead_days=5,
        )


# ============================================================
# REDISTRIBUTION ENGINE
# ============================================================


# ============================================================
# REDISTRIBUTION ENGINE
# ============================================================

def test_redistribution_basic_allocation():
    needs = [FacilityNeed("F2", "M1", 50)]
    supplies = [FacilitySurplus("F1", "B1", "M1", 100)]

    result = greedy_redistribution(needs, supplies)

    assert len(result) == 1
    assert result[0]["quantity_proposed"] == 50
    assert result[0]["source_facility_id"] == "F1"
    assert result[0]["destination_facility_id"] == "F2"


def test_redistribution_prevents_self_transfer():
    needs = [FacilityNeed("F1", "M1", 50)]
    supplies = [FacilitySurplus("F1", "B1", "M1", 100)]

    assert greedy_redistribution(needs, supplies) == []


def test_redistribution_limited_by_available_stock():
    needs = [FacilityNeed("F2", "M1", 100)]
    supplies = [FacilitySurplus("F1", "B1", "M1", 30)]

    result = greedy_redistribution(needs, supplies)

    assert sum(x["quantity_proposed"] for x in result) == 30


def test_redistribution_multiple_suppliers():
    needs = [FacilityNeed("F3", "M1", 100)]
    supplies = [
        FacilitySurplus("F1", "B1", "M1", 40),
        FacilitySurplus("F2", "B2", "M1", 60),
    ]

    result = greedy_redistribution(needs, supplies)

    assert len(result) == 2
    assert sum(x["quantity_proposed"] for x in result) == 100


def test_redistribution_prevents_double_allocation():
    needs = [
        FacilityNeed("F2", "M1", 80),
        FacilityNeed("F3", "M1", 80),
    ]
    supplies = [FacilitySurplus("F1", "B1", "M1", 100)]

    result = greedy_redistribution(needs, supplies)

    allocated = sum(x["quantity_proposed"] for x in result)

    assert allocated == 100
    assert allocated <= 100


def test_redistribution_negative_shortage():
    needs = [FacilityNeed("F2", "M1", -20)]
    supplies = [FacilitySurplus("F1", "B1", "M1", 100)]

    assert greedy_redistribution(needs, supplies) == []


def test_redistribution_negative_supply():
    needs = [FacilityNeed("F2", "M1", 50)]
    supplies = [FacilitySurplus("F1", "B1", "M1", -100)]

    assert greedy_redistribution(needs, supplies) == []


def test_redistribution_prioritizes_larger_shortage():
    needs = [
        FacilityNeed("F2", "M1", 20),
        FacilityNeed("F3", "M1", 80),
    ]
    supplies = [FacilitySurplus("F1", "B1", "M1", 50)]

    result = greedy_redistribution(needs, supplies)

    assert result[0]["destination_facility_id"] == "F3"
    assert result[0]["quantity_proposed"] == 50


def test_redistribution_empty_inputs():
    assert greedy_redistribution([], []) == []


def test_redistribution_never_mixes_medicines():
    needs = [FacilityNeed("F2", "M1", 50)]
    supplies = [FacilitySurplus("F1", "B1", "M2", 100)]

    assert greedy_redistribution(needs, supplies) == []


def test_redistribution_prioritizes_fefo():
    needs = [FacilityNeed("F2", "M1", 50)]
    supplies = [
        FacilitySurplus("F1", "LATER", "M1", 30, date(2027, 6, 1)),
        FacilitySurplus("F1", "EARLIER", "M1", 30, date(2027, 1, 1)),
    ]

    result = greedy_redistribution(
        needs,
        supplies,
        today=date(2026, 12, 10),
    )

    assert result[0]["batch_id"] == "EARLIER"
    assert result[0]["quantity_proposed"] == 30
    assert result[1]["batch_id"] == "LATER"
    assert result[1]["quantity_proposed"] == 20


def test_redistribution_excludes_expired_supply():
    needs = [FacilityNeed("F2", "M1", 50)]
    supplies = [
        FacilitySurplus("F1", "EXPIRED", "M1", 100, date(2026, 12, 9))
    ]

    result = greedy_redistribution(
        needs,
        supplies,
        today=date(2026, 12, 10),
    )

    assert result == []


def test_redistribution_rejects_duplicate_batch_entries():
    supplies = [
        FacilitySurplus("F1", "B1", "M1", 50),
        FacilitySurplus("F1", "B1", "M1", 100),
    ]

    with pytest.raises(ValueError, match="Duplicate supply batch"):
        greedy_redistribution(
            [FacilityNeed("F2", "M1", 50)],
            supplies,
        )


def test_redistribution_uses_decimal_quantities():
    needs = [FacilityNeed("F2", "M1", "10.500")]
    supplies = [FacilitySurplus("F1", "B1", "M1", "7.250")]

    result = greedy_redistribution(needs, supplies)

    assert result[0]["quantity_proposed"] == Decimal("7.250")


# ============================================================
# INVENTORY AVAILABILITY ENGINE
# ============================================================

INVENTORY_NOW = datetime(2026, 12, 10, 12, 0, tzinfo=timezone.utc)


def test_inventory_batch_availability():
    batch = {
        "id": "B1",
        "quantity_available": "100.000",
        "expiry_date": "2027-02-05",
        "status": "available",
    }

    reservations = [
        {
            "batch_id": "B1",
            "quantity": "20.000",
            "status": "active",
            "expires_at": None,
        }
    ]

    result = calculate_batch_availability(
        batch, reservations,
        today=TODAY, now=INVENTORY_NOW,
    )

    assert result["physical_quantity"] == Decimal("100.000")
    assert result["eligible_quantity"] == Decimal("100.000")
    assert result["reserved_quantity"] == Decimal("20.000")
    assert result["transferable_quantity"] == Decimal("80.000")


def test_inventory_expired_batch_not_transferable():
    batch = {
        "id": "B1",
        "quantity_available": 100,
        "expiry_date": "2026-12-09",
        "status": "available",
    }

    result = calculate_batch_availability(
        batch, [], today=TODAY, now=INVENTORY_NOW
    )

    assert result["physical_quantity"] == 100
    assert result["eligible_quantity"] == 0
    assert result["transferable_quantity"] == 0


def test_inventory_quarantined_batch_not_transferable():
    batch = {
        "id": "B1",
        "quantity_available": 100,
        "expiry_date": "2027-02-05",
        "status": "quarantined",
    }

    result = calculate_batch_availability(
        batch, [], today=TODAY, now=INVENTORY_NOW
    )

    assert result["physical_quantity"] == 100
    assert result["eligible_quantity"] == 0
    assert result["transferable_quantity"] == 0


def test_inventory_recalled_batch_not_transferable():
    batch = {
        "id": "B1",
        "quantity_available": 100,
        "expiry_date": "2027-02-05",
        "status": "recalled",
    }

    result = calculate_batch_availability(
        batch, [], today=TODAY, now=INVENTORY_NOW
    )

    assert result["transferable_quantity"] == 0


def test_inventory_depleted_batch_not_transferable():
    batch = {
        "id": "B1",
        "quantity_available": 0,
        "expiry_date": "2027-02-05",
        "status": "depleted",
    }

    result = calculate_batch_availability(
        batch, [], today=TODAY, now=INVENTORY_NOW
    )

    assert result["transferable_quantity"] == 0


def test_inventory_expired_reservation_does_not_consume_capacity():
    batch = {
        "id": "B1",
        "quantity_available": 100,
        "expiry_date": "2027-02-05",
        "status": "available",
    }

    reservations = [
        {
            "batch_id": "B1",
            "quantity": 40,
            "status": "active",
            "expires_at": "2026-12-10T11:00:00Z",
        }
    ]

    result = calculate_batch_availability(
        batch, reservations,
        today=TODAY, now=INVENTORY_NOW,
    )

    assert result["reserved_quantity"] == 0
    assert result["transferable_quantity"] == 100


def test_inventory_released_reservation_does_not_consume_capacity():
    batch = {
        "id": "B1",
        "quantity_available": 100,
        "expiry_date": "2027-02-05",
        "status": "available",
    }

    reservations = [
        {
            "batch_id": "B1",
            "quantity": 40,
            "status": "released",
            "expires_at": None,
        }
    ]

    result = calculate_batch_availability(
        batch, reservations,
        today=TODAY, now=INVENTORY_NOW,
    )

    assert result["reserved_quantity"] == 0
    assert result["transferable_quantity"] == 100


def test_inventory_reservations_cannot_make_transferable_stock_negative():
    batch = {
        "id": "B1",
        "quantity_available": 10,
        "expiry_date": "2027-02-05",
        "status": "available",
    }

    reservations = [
        {
            "batch_id": "B1",
            "quantity": 15,
            "status": "active",
            "expires_at": None,
        }
    ]

    result = calculate_batch_availability(
        batch, reservations,
        today=TODAY, now=INVENTORY_NOW,
    )

    assert result["reserved_quantity"] == 15
    assert result["transferable_quantity"] == 0


def test_inventory_preserves_decimal_quantities():
    batch = {
        "id": "B1",
        "quantity_available": "10.500",
        "expiry_date": "2027-02-05",
        "status": "available",
    }

    reservations = [
        {
            "batch_id": "B1",
            "quantity": "2.250",
            "status": "active",
            "expires_at": None,
        }
    ]

    result = calculate_batch_availability(
        batch, reservations,
        today=TODAY, now=INVENTORY_NOW,
    )

    assert result["transferable_quantity"] == Decimal("8.250")


def test_inventory_aggregates_multiple_batches():
    batches = [
        {
            "id": "B1",
            "quantity_available": 100,
            "expiry_date": "2027-02-05",
            "status": "available",
        },
        {
            "id": "B2",
            "quantity_available": 50,
            "expiry_date": "2027-01-01",
            "status": "available",
        },
    ]

    reservations = [
        {
            "batch_id": "B1",
            "quantity": 20,
            "status": "active",
            "expires_at": None,
        }
    ]

    result = calculate_inventory_totals(
        batches, reservations,
        today=TODAY, now=INVENTORY_NOW,
    )

    assert result["physical_quantity"] == 150
    assert result["eligible_quantity"] == 150
    assert result["reserved_quantity"] == 20
    assert result["transferable_quantity"] == 130
    assert result["batch_count"] == 2


# ============================================================
# DECISION ENGINE
# ============================================================

def test_decision_no_alerts():
    forecast_data = {"daily_prediction": 5}
    inventory = {"stockout_risk": "low"}
    procurement = {"recommended_order_quantity": 0}

    result = build_decision_summary(
        forecast_data,
        inventory,
        [],
        procurement,
    )

    assert result["signals"] == []


def test_decision_stockout_signal():
    inventory = {"stockout_risk": "critical"}

    result = build_decision_summary(
        {},
        inventory,
        [],
        {},
    )

    assert result["signals"][0]["type"] == "stockout"
    assert result["signals"][0]["priority"] == "high"


def test_decision_expiry_signal():
    expiry = [{"risk_level": "critical"}]

    result = build_decision_summary(
        {},
        {"stockout_risk": "low"},
        expiry,
        {},
    )

    assert result["signals"][0]["type"] == "expiry"


def test_decision_procurement_signal():
    procurement = {"recommended_order_quantity": 50}

    result = build_decision_summary(
        {},
        {"stockout_risk": "low"},
        [],
        procurement,
    )

    assert result["signals"][0]["type"] == "procurement"
    assert result["signals"][0]["priority"] == "medium"


def test_decision_multiple_signals():
    inventory = {"stockout_risk": "high"}
    expiry = [{"risk_level": "high"}]
    procurement = {"recommended_order_quantity": 50}

    result = build_decision_summary(
        {"daily_prediction": 10},
        inventory,
        expiry,
        procurement,
    )

    signal_types = {x["type"] for x in result["signals"]}

    assert signal_types == {
        "stockout",
        "expiry",
        "procurement",
    }


def test_decision_preserves_input_data():
    forecast_data = {"daily_prediction": 10}
    inventory = {"stockout_risk": "low"}
    procurement = {"recommended_order_quantity": 0}

    result = build_decision_summary(
        forecast_data,
        inventory,
        [],
        procurement,
    )

    assert result["forecast"] is forecast_data
    assert result["inventory"] is inventory
    assert result["procurement"] is procurement



def test_forecast_uses_chronological_validation():
    values = [10, 12, 11, 14, 13, 15, 14, 16, 18, 17]

    result = forecast(values, horizon_days=14)

    assert result["validation_method"] == "rolling_origin_chronological"
    assert result["history_points"] == len(values)
    assert "moving_average" in result["model_metrics"]
    assert "weighted_moving_average" in result["model_metrics"]
    assert "exponential_smoothing" in result["model_metrics"]


def test_model_evaluation_has_error_metrics():
    from app.engines.forecasting import evaluate_model

    result = evaluate_model(
        [10, 12, 14, 16, 18, 20, 22],
        moving_average,
    )

    assert result["samples"] > 0
    assert result["mae"] >= 0
    assert result["rmse"] >= 0
    assert result["wape"] >= 0


def test_forecast_short_history_uses_baseline():
    result = forecast([10, 20, 30], horizon_days=14)

    assert result["model_name"] == "weighted_moving_average_baseline"
    assert result["validation_method"] == "insufficient_history"


def test_forecast_handles_zero_history():
    result = forecast([0, 0, 0, 0, 0, 0, 0])

    assert result["daily_prediction"] == 0
    assert result["predicted_demand"] == 0
