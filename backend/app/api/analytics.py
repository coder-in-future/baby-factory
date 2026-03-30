from typing import Literal

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.analytics import (
    InventoryChangePoint,
    ProductionVolumePoint,
    SalesTrendPoint,
    SummaryMetrics,
)
from app.services import analytics_service

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/summary", response_model=SummaryMetrics)
def analytics_summary(db: Session = Depends(get_db)) -> SummaryMetrics:
    return analytics_service.summary(db)


@router.get("/production-volume", response_model=list[ProductionVolumePoint])
def production_volume(db: Session = Depends(get_db)) -> list[ProductionVolumePoint]:
    return analytics_service.production_volume_by_day(db)


@router.get("/sales-trends", response_model=list[SalesTrendPoint])
def sales_trends(
    grain: Literal["daily", "weekly"] = Query("daily"),
    db: Session = Depends(get_db),
) -> list[SalesTrendPoint]:
    return analytics_service.sales_trends(db, grain=grain)


@router.get("/inventory-changes", response_model=list[InventoryChangePoint])
def inventory_changes(db: Session = Depends(get_db)) -> list[InventoryChangePoint]:
    return analytics_service.inventory_changes_by_day(db)
