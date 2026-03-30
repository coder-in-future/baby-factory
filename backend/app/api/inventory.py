from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.inventory import MovementType
from app.schemas.inventory import InventoryBalanceRead, InventoryMovementRead, StockAdjustmentCreate
from app.services import inventory_service

router = APIRouter(prefix="/inventory", tags=["inventory"])


@router.get("/balances", response_model=list[InventoryBalanceRead])
def list_balances(db: Session = Depends(get_db)) -> list[InventoryBalanceRead]:
    return inventory_service.list_balances(db)


@router.get("/movements", response_model=list[InventoryMovementRead])
def list_movements(
    product_id: int | None = None,
    limit: int = 200,
    db: Session = Depends(get_db),
) -> list[InventoryMovementRead]:
    return inventory_service.list_movements(db, product_id=product_id, limit=limit)


@router.post("/adjustments", response_model=InventoryMovementRead, status_code=201)
def stock_adjustment(data: StockAdjustmentCreate, db: Session = Depends(get_db)) -> InventoryMovementRead:
    if data.quantity_delta == 0:
        raise HTTPException(status_code=400, detail="quantity_delta cannot be zero")
    mtype = MovementType.ADJUSTMENT_IN if data.quantity_delta > 0 else MovementType.ADJUSTMENT_OUT
    try:
        mov = inventory_service.apply_movement(
            db,
            product_id=data.product_id,
            quantity_delta=data.quantity_delta,
            movement_type=mtype,
            reference_id=None,
            note=data.note,
        )
        db.commit()
        db.refresh(mov)
        return mov
    except ValueError as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e)) from e
