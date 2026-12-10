from datetime import date
from pydantic import BaseModel, Field

class BatchCreate(BaseModel):
    facility_id: str
    medicine_id: str
    batch_number: str = Field(min_length=1, max_length=100)
    quantity_received: int = Field(gt=0)
    expiry_date: date
    unit_cost: float | None = Field(default=None, ge=0)
    storage_location: str | None = None

class ConsumptionCreate(BaseModel):
    facility_id: str
    medicine_id: str
    consumption_date: date
    quantity_consumed: int = Field(gt=0)


class StockAdjustmentCreate(BaseModel):
    facility_id: str
    batch_id: str
    adjustment_type: str = Field(
        pattern="^(adjustment_in|adjustment_out)$"
    )
    quantity: float = Field(gt=0, allow_inf_nan=False)
    reason: str = Field(min_length=3, max_length=500)
