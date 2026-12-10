
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException

from app.core.permissions import (
    get_current_profile,
    NETWORK_ADMIN,
    assert_facility_access,
)
from app.schemas.common import SimulationRequest
from app.services.repository import Repository


router = APIRouter(
    prefix="/simulations",
    tags=["What-if Simulations"],
)


def get_utc_timestamp() -> str:
    """Return the current UTC timestamp in ISO 8601 format."""
    return datetime.now(timezone.utc).isoformat()


def build_simulation_result(snapshot: dict) -> dict:
    """Build a simulation response without modifying live inventory."""
    return {
        "scenario": snapshot,
        "status": "simulated_only",
        "note": "No live inventory rows are modified by this endpoint.",
        "demand_adjusted": None,
    }


@router.post("")
def run_simulation(
    payload: SimulationRequest,
    profile: dict = Depends(get_current_profile),
):
    if payload.facility_id:
        assert_facility_access(profile, payload.facility_id)
    elif profile["role"] != NETWORK_ADMIN:
        raise HTTPException(
            status_code=422,
            detail="facility_id is required",
        )

    snapshot = payload.model_dump(mode="json")
    result = build_simulation_result(snapshot)

    if profile["role"] == "demo_viewer":
        if not payload.facility_id or not payload.medicine_id:
            raise HTTPException(
                status_code=422,
                detail="A facility and medicine are required for demo simulations.",
            )

        return {
            "result": result,
            "record": None,
            "demo": True,
            "message": "Simulation completed without saving a database record.",
        }

    record = Repository("simulation_runs").insert({
        "scenario_name": payload.scenario_name,
        "scenario_type": payload.scenario_type,
        "input_snapshot": snapshot,
        "results": result,
        "status": "completed",
        "created_by": profile["id"],
        "completed_at": get_utc_timestamp(),
    })

    return {
        "result": result,
        "record": record,
    }
