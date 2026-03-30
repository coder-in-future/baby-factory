from datetime import datetime, timezone
from decimal import Decimal

from sqlalchemy.orm import Session

from app.models.inventory import MovementType
from app.models.sale import Sale
from app.schemas.sale import SaleCreate
from app.services import inventory_service


def create_sale(db: Session, data: SaleCreate) -> Sale:
    total = (Decimal(data.quantity) * data.unit_price).quantize(Decimal("0.0001"))
    sold_at = data.sold_at or datetime.now(timezone.utc)
    sale = Sale(
        product_id=data.product_id,
        quantity=data.quantity,
        unit_price=data.unit_price,
        total_revenue=total,
        sold_at=sold_at,
        order_ref=data.order_ref,
        notes=data.notes,
    )
    db.add(sale)
    db.flush()
    inventory_service.apply_movement(
        db,
        product_id=data.product_id,
        quantity_delta=-data.quantity,
        movement_type=MovementType.SALE,
        reference_id=sale.id,
        note=data.notes,
    )
    db.refresh(sale)
    return sale


def list_sales(db: Session, *, product_id: int | None = None, limit: int = 500) -> list[Sale]:
    q = db.query(Sale).order_by(Sale.sold_at.desc())
    if product_id is not None:
        q = q.filter(Sale.product_id == product_id)
    return q.limit(limit).all()
