from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.sale import SaleCreate, SaleRead
from app.services import product_service
from app.services import sales_service

router = APIRouter(prefix="/sales", tags=["sales"])


@router.get("", response_model=list[SaleRead])
def list_sales(product_id: int | None = None, db: Session = Depends(get_db)) -> list[SaleRead]:
    return sales_service.list_sales(db, product_id=product_id)


@router.post("", response_model=SaleRead, status_code=201)
def create_sale(data: SaleCreate, db: Session = Depends(get_db)) -> SaleRead:
    if product_service.get_product(db, data.product_id) is None:
        raise HTTPException(status_code=404, detail="Product not found")
    try:
        sale = sales_service.create_sale(db, data)
        db.commit()
        db.refresh(sale)
        return sale
    except ValueError as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e)) from e
