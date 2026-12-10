
from decimal import Decimal

import pytest

from app.core.serialization import (
    quantity_to_json,
    serialize_quantity_fields,
    serialize_quantity_rows,
)


def test_integer_quantity():
    assert quantity_to_json(Decimal("12.000")) == 12


def test_fractional_quantity():
    assert quantity_to_json(Decimal("12.375")) == 12.375


def test_string_quantity():
    assert quantity_to_json("7.250") == 7.25


def test_none_quantity():
    assert quantity_to_json(None) == 0


@pytest.mark.parametrize(
    "value",
    ["NaN", "Infinity", "-Infinity", "invalid"],
)
def test_invalid_quantity_rejected(value):
    with pytest.raises(ValueError):
        quantity_to_json(value)


def test_serialize_quantity_fields_preserves_other_fields():
    record = {
        "medicine_id": "medicine-1",
        "quantity_available": Decimal("10.500"),
        "status": "available",
    }

    result = serialize_quantity_fields(
        record,
        {"quantity_available"},
    )

    assert result == {
        "medicine_id": "medicine-1",
        "quantity_available": 10.5,
        "status": "available",
    }


def test_serialize_quantity_rows():
    rows = [
        {"quantity_available": Decimal("10.250")},
        {"quantity_available": Decimal("5.000")},
    ]

    result = serialize_quantity_rows(
        rows,
        {"quantity_available"},
    )

    assert result == [
        {"quantity_available": 10.25},
        {"quantity_available": 5},
    ]


def test_unselected_fields_remain_unchanged():
    record = {
        "quantity_available": Decimal("10.500"),
        "other_quantity": Decimal("2.250"),
    }

    result = serialize_quantity_fields(
        record,
        {"quantity_available"},
    )

    assert result["quantity_available"] == 10.5
    assert result["other_quantity"] == Decimal("2.250")
