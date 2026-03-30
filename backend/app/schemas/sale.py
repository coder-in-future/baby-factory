from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class SaleCreate(BaseModel):
    product_id: int
    quantity: int = Field(..., gt=0)
    unit_price: Decimal = Field(..., ge=0)
    sold_at: datetime | None = None
    order_ref: str | None = Field(None, max_length=128)
    notes: str | None = None


class SaleRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    product_id: int
    quantity: int
    unit_price: Decimal
    total_revenue: Decimal
    sold_at: datetime
    order_ref: str | None
    notes: str | None
    created_at: datetime
