from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.product import ProductCreate, ProductRead, ProductUpdate
from app.services import product_service

router = APIRouter(prefix="/products", tags=["products"])


@router.get("", response_model=list[ProductRead])
def list_products(db: Session = Depends(get_db)) -> list[ProductRead]:
    return product_service.list_products(db)


@router.post("", response_model=ProductRead, status_code=201)
def create_product(data: ProductCreate, db: Session = Depends(get_db)) -> ProductRead:
    try:
        p = product_service.create_product(db, data)
        db.commit()
        db.refresh(p)
        return p
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) from e


@router.patch("/{product_id}", response_model=ProductRead)
def update_product(product_id: int, data: ProductUpdate, db: Session = Depends(get_db)) -> ProductRead:
    try:
        p = product_service.update_product(db, product_id, data)
        db.commit()
        db.refresh(p)
        return p
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e)) from e
