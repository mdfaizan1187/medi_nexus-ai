from fastapi import APIRouter, Depends

from app.core.permissions import get_current_profile, NETWORK_ADMIN
from app.db.supabase import get_supabase_client
from app.services.repository import Repository

router = APIRouter(prefix="/alerts", tags=["Alerts"])


@router.get("/expiry")
def expiry_alerts(profile: dict = Depends(get_current_profile)):
    """Return alerts scoped through their owning inventory batches."""
    if profile["role"] == NETWORK_ADMIN:
        return Repository("expiry_alerts").list()

    facility_id = profile.get("facility_id")
    if not facility_id:
        return []

    batches = Repository("inventory_batches").list(
        filters={"facility_id": facility_id},
    )
    batch_ids = [batch["id"] for batch in batches]
    if not batch_ids:
        return []

    client = get_supabase_client()
    alerts = []
    # Supabase .in_ requests are chunked to keep URL/query sizes bounded.
    for start in range(0, len(batch_ids), 100):
        chunk = batch_ids[start:start + 100]
        offset = 0
        while True:
            response = (
                client.table("expiry_alerts")
                .select("*")
                .in_("batch_id", chunk)
                .range(offset, offset + 499)
                .execute()
            )
            page = response.data or []
            alerts.extend(page)
            if len(page) < 500:
                break
            offset += 500
    return alerts
