
from decimal import Decimal, InvalidOperation


def quantity_to_json(value):
    """
    Convert a database or Decimal quantity into a JSON-compatible number.

    PostgreSQL numeric(14,3) values fit within the useful precision
    of Python/JavaScript JSON numeric representations.
    """
    if value is None:
        return 0

    try:
        quantity = Decimal(str(value))
    except (InvalidOperation, ValueError, TypeError):
        raise ValueError("Invalid inventory quantity")

    if not quantity.is_finite():
        raise ValueError("Inventory quantity must be finite")

    if quantity == quantity.to_integral_value():
        return int(quantity)

    return float(quantity)


def serialize_quantity_fields(record: dict, fields: set[str]) -> dict:
    """Normalize selected quantity fields in a response dictionary."""
    return {
        **record,
        **{
            field: quantity_to_json(record[field])
            for field in fields
            if field in record
        },
    }


def serialize_quantity_rows(rows: list[dict], fields: set[str]) -> list[dict]:
    """Normalize selected quantity fields across response rows."""
    return [
        serialize_quantity_fields(row, fields)
        for row in rows
    ]
