from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ProductionBatchCreate(BaseModel):
    product_id: int
    quantity_produced: int = Field(..., gt=0)
    batch_code: str | None = Field(None, max_length=64)
    started_at: datetime | None = None
    completed_at: datetime | None = None
    notes: str | None = None


class ProductionBatchRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    product_id: int
    batch_code: str | None
    quantity_produced: int
    started_at: datetime | None
    completed_at: datetime
    notes: str | None
    created_at: datetime
