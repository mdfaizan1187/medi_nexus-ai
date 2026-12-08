from fastapi import APIRouter, Depends, HTTPException
from app.core.permissions import get_current_profile, assert_facility_access
from app.services.repository import Repository
from app.engines.forecasting import forecast, inventory_metrics

router = APIRouter(prefix="/forecasting", tags=["Forecasting"])

@router.get("/predict")
def predict(facility_id: str, medicine_id: str, horizon_days: int = 14,
            profile: dict = Depends(get_current_profile)):
    assert_facility_access(profile, facility_id)
    rows = Repository("daily_consumption").list({"facility_id": facility_id, "medicine_id": medicine_id}, limit=365)
    values = [int(r["quantity_consumed"]) for r in sorted(rows, key=lambda x: x["consumption_date"])]
    if not values:
        raise HTTPException(status_code=404, detail="No consumption history found")
    return forecast(values, horizon_days)

@router.get("/metrics")
def metrics(facility_id: str, medicine_id: str, lead_days: int = 7,
            profile: dict = Depends(get_current_profile)):
    assert_facility_access(profile, facility_id)
    batches = Repository("inventory_batches").list({"facility_id": facility_id, "medicine_id": medicine_id})
    on_hand = sum(int(b.get("quantity_available") or 0) for b in batches if b.get("status") == "active")
    rows = Repository("daily_consumption").list({"facility_id": facility_id, "medicine_id": medicine_id}, limit=30)
    adc = sum(int(r["quantity_consumed"]) for r in rows) / len(rows) if rows else 0
    return inventory_metrics(on_hand, adc, lead_days)
