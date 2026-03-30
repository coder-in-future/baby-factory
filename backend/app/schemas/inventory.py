from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.inventory import MovementType


class StockAdjustmentCreate(BaseModel):
    product_id: int
    quantity_delta: int = Field(..., description="Positive adds stock, negative removes")
    note: str | None = None


class InventoryBalanceRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    product_id: int
    quantity: int


class InventoryMovementRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    product_id: int
    quantity_delta: int
    movement_type: MovementType
    reference_id: int | None
    note: str | None
    created_at: datetime
