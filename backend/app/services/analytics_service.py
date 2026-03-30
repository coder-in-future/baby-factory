"""
Aggregations for dashboards. Uses SQLAlchemy func.* — swap dialect + URL for PostgreSQL
without changing query structure (see docs/FUTURE_SCALING.md).
"""

from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.inventory import InventoryMovement
from app.models.product import Product
from app.models.production import ProductionBatch
from app.models.sale import Sale
from app.schemas.analytics import (
    InventoryChangePoint,
    ProductionVolumePoint,
    SalesTrendPoint,
    SummaryMetrics,
)


def summary(db: Session) -> SummaryMetrics:
    prod_units = db.scalar(select(func.coalesce(func.sum(ProductionBatch.quantity_produced), 0))) or 0
    sale_units = db.scalar(select(func.coalesce(func.sum(Sale.quantity), 0))) or 0
    revenue = db.scalar(select(func.coalesce(func.sum(Sale.total_revenue), 0))) or Decimal("0")
    n_products = db.scalar(select(func.count(Product.id))) or 0
    return SummaryMetrics(
        total_production_units=int(prod_units),
        total_sales_units=int(sale_units),
        total_revenue=Decimal(str(revenue)),
        products_count=int(n_products),
    )


def production_volume_by_day(db: Session) -> list[ProductionVolumePoint]:
    day = func.date(ProductionBatch.completed_at)
    stmt = (
        select(day.label("period"), func.sum(ProductionBatch.quantity_produced).label("units"))
        .group_by(day)
        .order_by(day)
    )
    rows = db.execute(stmt).all()
    return [ProductionVolumePoint(period=_to_date(r.period), units=int(r.units or 0)) for r in rows]


def sales_trends(db: Session, *, grain: str = "daily") -> list[SalesTrendPoint]:
    if grain == "weekly":
        iy = func.strftime("%G", Sale.sold_at)
        iw = func.strftime("%V", Sale.sold_at)
        stmt = (
            select(
                iy.label("iy"),
                iw.label("iw"),
                func.sum(Sale.quantity).label("units"),
                func.sum(Sale.total_revenue).label("revenue"),
            )
            .group_by(iy, iw)
            .order_by(iy, iw)
        )
        rows = db.execute(stmt).all()
        out: list[SalesTrendPoint] = []
        for r in rows:
            p = _iso_week_to_monday(int(r.iy), int(r.iw))
            out.append(
                SalesTrendPoint(
                    period=p,
                    units=int(r.units or 0),
                    revenue=Decimal(str(r.revenue or 0)),
                )
            )
        return out

    day = func.date(Sale.sold_at)
    stmt = (
        select(
            day.label("period"),
            func.sum(Sale.quantity).label("units"),
            func.sum(Sale.total_revenue).label("revenue"),
        )
        .group_by(day)
        .order_by(day)
    )
    rows = db.execute(stmt).all()
    return [
        SalesTrendPoint(
            period=_to_date(r.period),
            units=int(r.units or 0),
            revenue=Decimal(str(r.revenue or 0)),
        )
        for r in rows
    ]


def inventory_changes_by_day(db: Session) -> list[InventoryChangePoint]:
    day = func.date(InventoryMovement.created_at)
    stmt = (
        select(day.label("period"), func.sum(InventoryMovement.quantity_delta).label("net"))
        .group_by(day)
        .order_by(day)
    )
    rows = db.execute(stmt).all()
    return [InventoryChangePoint(period=_to_date(r.period), net_change=int(r.net or 0)) for r in rows]


def _to_date(val: object) -> date:
    if isinstance(val, datetime):
        return val.date()
    if isinstance(val, date):
        return val
    s = str(val).strip()[:10]
    return date.fromisoformat(s)


def _iso_week_to_monday(iso_year: int, iso_week: int) -> date:
    """Monday of ISO week (for chart x-axis)."""
    return datetime.strptime(f"{iso_year} {iso_week} 1", "%G %V %u").date()
