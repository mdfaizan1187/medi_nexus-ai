from fastapi import APIRouter, Depends
from app.core.permissions import get_current_profile, assert_facility_access
from app.services.repository import Repository
from app.engines.forecasting import forecast, inventory_metrics
from app.engines.expiry import expiry_assessment
from app.engines.procurement import calculate_procurement
from app.engines.decision import build_decision_summary

router = APIRouter(prefix="/decision", tags=["Decision Intelligence"])

@router.get("/facility")
def facility_decisions(facility_id: str, medicine_id: str,
                       profile: dict = Depends(get_current_profile)):
    assert_facility_access(profile, facility_id)
    batches = Repository("inventory_batches").list({"facility_id": facility_id, "medicine_id": medicine_id})
    consumption = Repository("daily_consumption").list({"facility_id": facility_id, "medicine_id": medicine_id}, limit=90)
    values = [int(x["quantity_consumed"]) for x in sorted(consumption, key=lambda x: x["consumption_date"])]
    adc = sum(values) / len(values) if values else 0
    stock = sum(int(b.get("quantity_available") or 0) for b in batches if b.get("status") == "active")
    f = forecast(values) if values else {"predicted_demand": 0, "model_name": "no_data"}
    inv = inventory_metrics(stock, adc)
    exp = [expiry_assessment(b, adc) for b in batches if b.get("expiry_date")]
    proc = calculate_procurement(stock, 0, 0, adc, 7)
    return build_decision_summary(f, inv, exp, proc)
