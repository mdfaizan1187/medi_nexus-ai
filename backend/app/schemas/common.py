from pydantic import BaseModel, Field
from typing import Any

class MessageResponse(BaseModel):
    status: str = "success"
    message: str

class SimulationRequest(BaseModel):
    scenario_name: str = Field(min_length=2, max_length=120)
    scenario_type: str = Field(min_length=2, max_length=60)
    facility_id: str | None = None
    medicine_id: str | None = None
    demand_multiplier: float = Field(default=1.0, ge=0.0, le=10.0)
    supply_adjustment: int = Field(default=0, ge=-1000000, le=1000000)
    horizon_days: int = Field(default=14, ge=1, le=90)
    assumptions: dict[str, Any] = Field(default_factory=dict)
