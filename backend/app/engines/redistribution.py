from dataclasses import dataclass

@dataclass
class FacilityNeed:
    facility_id: str
    shortage: int

@dataclass
class FacilitySurplus:
    facility_id: str
    batch_id: str
    medicine_id: str
    transferable_quantity: int

def greedy_redistribution(needs: list[FacilityNeed], supplies: list[FacilitySurplus]) -> list[dict]:
    """Deterministic baseline allocation; replace/augment with OR-Tools for network optimization."""
    remaining = {s.batch_id: max(0, s.transferable_quantity) for s in supplies}
    proposals = []
    for need in sorted(needs, key=lambda x: x.shortage, reverse=True):
        gap = max(0, need.shortage)
        for supply in supplies:
            available = remaining[supply.batch_id]
            if gap <= 0:
                break
            if available <= 0 or supply.facility_id == need.facility_id:
                continue
            qty = min(gap, available)
            proposals.append({
                "source_facility_id": supply.facility_id,
                "destination_facility_id": need.facility_id,
                "medicine_id": supply.medicine_id,
                "batch_id": supply.batch_id,
                "quantity_proposed": qty,
            })
            remaining[supply.batch_id] -= qty
            gap -= qty
    return proposals
