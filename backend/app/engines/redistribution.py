
from dataclasses import dataclass
from datetime import date
from decimal import Decimal, InvalidOperation
from typing import TypeAlias


Quantity: TypeAlias = Decimal | int | float | str


def to_quantity(value: Quantity) -> Decimal:
    """Convert supported numeric values without binary float arithmetic."""
    try:
        quantity = Decimal(str(value))
    except (InvalidOperation, ValueError, TypeError):
        raise ValueError("Quantity must be a valid number")

    if not quantity.is_finite():
        raise ValueError("Quantity must be finite")

    return quantity


@dataclass(frozen=True)
class FacilityNeed:
    facility_id: str
    medicine_id: str
    shortage: Quantity


@dataclass(frozen=True)
class FacilitySurplus:
    facility_id: str
    batch_id: str
    medicine_id: str
    transferable_quantity: Quantity
    expiry_date: date | None = None


def validate_supplies(
    supplies: list[FacilitySurplus],
) -> dict[str, Decimal]:
    """Validate batch identity and initialize remaining quantities."""
    remaining: dict[str, Decimal] = {}

    for supply in supplies:
        if not supply.batch_id:
            raise ValueError("Batch ID is required")

        if supply.batch_id in remaining:
            raise ValueError(
                f"Duplicate supply batch: {supply.batch_id}"
            )

        quantity = to_quantity(supply.transferable_quantity)
        remaining[supply.batch_id] = max(Decimal("0"), quantity)

    return remaining


def supply_sort_key(supply: FacilitySurplus) -> tuple:
    """Sort eligible supplies using FEFO; missing expiry goes last."""
    expiry = supply.expiry_date or date.max
    return expiry, supply.batch_id


def greedy_redistribution(
    needs: list[FacilityNeed],
    supplies: list[FacilitySurplus],
    today: date | None = None,
) -> list[dict]:
    """
    Allocate transferable stock to matching medicine shortages.

    This is a recommendation engine only. It does not reserve or
    mutate inventory.
    """
    today = today or date.today()
    remaining = validate_supplies(supplies)

    eligible_supplies = sorted(
        [
            supply
            for supply in supplies
            if supply.expiry_date is None
            or supply.expiry_date >= today
        ],
        key=supply_sort_key,
    )

    normalized_needs = []

    for need in needs:
        shortage = max(Decimal("0"), to_quantity(need.shortage))

        if shortage > 0:
            normalized_needs.append((need, shortage))

    normalized_needs.sort(
        key=lambda item: (
            -item[1],
            item[0].facility_id,
            item[0].medicine_id,
        )
    )

    proposals = []

    for need, shortage in normalized_needs:
        gap = shortage

        for supply in eligible_supplies:
            if gap <= 0:
                break

            if supply.facility_id == need.facility_id:
                continue

            if supply.medicine_id != need.medicine_id:
                continue

            available = remaining[supply.batch_id]

            if available <= 0:
                continue

            quantity = min(gap, available)

            proposals.append(
                {
                    "source_facility_id": supply.facility_id,
                    "destination_facility_id": need.facility_id,
                    "medicine_id": supply.medicine_id,
                    "batch_id": supply.batch_id,
                    "quantity_proposed": quantity,
                }
            )

            remaining[supply.batch_id] -= quantity
            gap -= quantity

    return proposals

def test_redistribution_never_mixes_medicines():
    needs = [FacilityNeed("F2", "M1", 50)]

    supplies = [
        FacilitySurplus("F1", "B1", "M2", 100),
    ]

    assert greedy_redistribution(needs, supplies) == []


def test_redistribution_prioritizes_fefo():
    needs = [FacilityNeed("F2", "M1", 50)]

    supplies = [
        FacilitySurplus(
            "F1", "LATER", "M1", 30,
            date(2027, 6, 1),
        ),
        FacilitySurplus(
            "F1", "EARLIER", "M1", 30,
            date(2027, 1, 1),
        ),
    ]

    result = greedy_redistribution(
        needs, supplies, today=date(2026, 12, 10)
    )

    assert result[0]["batch_id"] == "EARLIER"
    assert result[0]["quantity_proposed"] == 30
    assert result[1]["batch_id"] == "LATER"
    assert result[1]["quantity_proposed"] == 20


def test_redistribution_excludes_expired_supply():
    needs = [FacilityNeed("F2", "M1", 50)]

    supplies = [
        FacilitySurplus(
            "F1", "EXPIRED", "M1", 100,
            date(2026, 12, 9),
        ),
    ]

    result = greedy_redistribution(
        needs, supplies, today=date(2026, 12, 10)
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

    supplies = [
        FacilitySurplus("F1", "B1", "M1", "7.250"),
    ]

    result = greedy_redistribution(needs, supplies)

    assert result[0]["quantity_proposed"] == Decimal("7.250")

