from datetime import date
from decimal import Decimal

from pydantic import BaseModel


class SummaryMetrics(BaseModel):
    total_production_units: int
    total_sales_units: int
    total_revenue: Decimal
    products_count: int


class ProductionVolumePoint(BaseModel):
    period: date
    units: int


class SalesTrendPoint(BaseModel):
    period: date
    units: int
    revenue: Decimal


class InventoryChangePoint(BaseModel):
    period: date
    net_change: int
