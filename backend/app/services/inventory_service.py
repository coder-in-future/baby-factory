from sqlalchemy.orm import Session

from app.models.inventory import InventoryBalance, InventoryMovement, MovementType


def get_or_create_balance(db: Session, product_id: int) -> InventoryBalance:
    row = db.get(InventoryBalance, product_id)
    if row is None:
        row = InventoryBalance(product_id=product_id, quantity=0)
        db.add(row)
        db.flush()
    return row


def apply_movement(
    db: Session,
    *,
    product_id: int,
    quantity_delta: int,
    movement_type: MovementType,
    reference_id: int | None = None,
    note: str | None = None,
) -> InventoryMovement:
    """Update running balance and append an audit row (single transaction)."""
    balance = get_or_create_balance(db, product_id)
    new_qty = balance.quantity + quantity_delta
    if new_qty < 0:
        raise ValueError("Insufficient stock for this operation")
    balance.quantity = new_qty
    mov = InventoryMovement(
        product_id=product_id,
        quantity_delta=quantity_delta,
        movement_type=movement_type,
        reference_id=reference_id,
        note=note,
    )
    db.add(mov)
    db.flush()
    return mov


def list_balances(db: Session) -> list[InventoryBalance]:
    return db.query(InventoryBalance).order_by(InventoryBalance.product_id).all()


def list_movements(db: Session, *, product_id: int | None = None, limit: int = 200) -> list[InventoryMovement]:
    q = db.query(InventoryMovement).order_by(InventoryMovement.created_at.desc())
    if product_id is not None:
        q = q.filter(InventoryMovement.product_id == product_id)
    return q.limit(limit).all()
