from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.production import ProductionBatchCreate, ProductionBatchRead
from app.services import product_service
from app.services import production_service

router = APIRouter(prefix="/production", tags=["production"])


@router.get("/batches", response_model=list[ProductionBatchRead])
def list_batches(
    product_id: int | None = None,
    db: Session = Depends(get_db),
) -> list[ProductionBatchRead]:
    return production_service.list_batches(db, product_id=product_id)


@router.post("/batches", response_model=ProductionBatchRead, status_code=201)
def create_batch(data: ProductionBatchCreate, db: Session = Depends(get_db)) -> ProductionBatchRead:
    if product_service.get_product(db, data.product_id) is None:
        raise HTTPException(status_code=404, detail="Product not found")
    try:
        batch = production_service.create_batch(db, data)
        db.commit()
        db.refresh(batch)
        return batch
    except ValueError as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e)) from e
