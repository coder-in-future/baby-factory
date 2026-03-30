from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.models.production import ProductionBatch
from app.models.inventory import MovementType
from app.schemas.production import ProductionBatchCreate
from app.services import inventory_service


def create_batch(db: Session, data: ProductionBatchCreate) -> ProductionBatch:
    completed = data.completed_at or datetime.now(timezone.utc)
    batch = ProductionBatch(
        product_id=data.product_id,
        batch_code=data.batch_code,
        quantity_produced=data.quantity_produced,
        started_at=data.started_at,
        completed_at=completed,
        notes=data.notes,
    )
    db.add(batch)
    db.flush()
    inventory_service.apply_movement(
        db,
        product_id=data.product_id,
        quantity_delta=data.quantity_produced,
        movement_type=MovementType.PRODUCTION_OUTPUT,
        reference_id=batch.id,
        note=data.notes,
    )
    db.refresh(batch)
    return batch


def list_batches(db: Session, *, product_id: int | None = None, limit: int = 500) -> list[ProductionBatch]:
    q = db.query(ProductionBatch).order_by(ProductionBatch.completed_at.desc())
    if product_id is not None:
        q = q.filter(ProductionBatch.product_id == product_id)
    return q.limit(limit).all()
