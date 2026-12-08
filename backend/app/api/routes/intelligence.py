from fastapi import APIRouter, Depends, HTTPException, Query
from datetime import date, timedelta
from app.db.supabase import get_supabase_client
from app.core.security import get_current_profile
from app.api.routes.inventory import check_scope
from app.services.forecasting import moving_average_forecast, calculate_stock_metrics

router = APIRouter(prefix="/api/v1/intelligence", tags=["Intelligence"])

@router.get("/forecast/{facility_id}/{medicine_id}")
def forecast(facility_id: str, medicine_id: str, horizon_days: int = Query(30, ge=1, le=365),
             profile=Depends(get_current_profile), client=Depends(get_supabase_client)):
    check_scope(profile, facility_id)
    start = (date.today() - timedelta(days=365)).isoformat()
    history = (client.table("daily_consumption").select("consumption_date,quantity_consumed")
               .eq("facility_id", facility_id).eq("medicine_id", medicine_id)
               .gte("consumption_date", start).order("consumption_date").execute().data)
    result = moving_average_forecast(history, horizon_days)
    result.update({"facility_id": facility_id, "medicine_id": medicine_id})
    return result

@router.get("/stock-risk/{facility_id}/{medicine_id}")
def stock_risk(facility_id: str, medicine_id: str, lead_days: int = Query(7, ge=0, le=365),
               profile=Depends(get_current_profile), client=Depends(get_supabase_client)):
    check_scope(profile, facility_id)
    batches = (client.table("inventory_batches").select("quantity_available,expiry_date,status")
               .eq("facility_id", facility_id).eq("medicine_id", medicine_id).execute().data)
    today = date.today().isoformat()
    usable = sum(int(b["quantity_available"] or 0) for b in batches
                 if b.get("expiry_date", "") >= today and b.get("status") not in ("expired", "quarantined"))
    start = (date.today() - timedelta(days=30)).isoformat()
    history = (client.table("daily_consumption").select("quantity_consumed")
               .eq("facility_id", facility_id).eq("medicine_id", medicine_id)
               .gte("consumption_date", start).execute().data)
    adc = sum(float(x["quantity_consumed"] or 0) for x in history) / 30
    return {"facility_id": facility_id, "medicine_id": medicine_id,
            "usable_stock": usable, **calculate_stock_metrics(usable, adc, lead_days)}
