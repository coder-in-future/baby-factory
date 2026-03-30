from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.models.inventory import InventoryBalance
from app.models.product import Product
from app.schemas.product import ProductCreate, ProductUpdate


def create_product(db: Session, data: ProductCreate) -> Product:
    existing = db.query(Product).filter(Product.sku == data.sku).first()
    if existing:
        raise ValueError(f"SKU already exists: {data.sku}")
    p = Product(
        sku=data.sku.strip(),
        name=data.name.strip(),
        unit=data.unit.strip() or "unit",
        description=data.description,
    )
    db.add(p)
    db.flush()
    db.add(InventoryBalance(product_id=p.id, quantity=0))
    db.flush()
    return p


def get_product(db: Session, product_id: int) -> Product | None:
    return db.get(Product, product_id)


def list_products(db: Session) -> list[Product]:
    return db.query(Product).order_by(Product.sku).all()


def update_product(db: Session, product_id: int, data: ProductUpdate) -> Product:
    p = db.get(Product, product_id)
    if p is None:
        raise ValueError("Product not found")
    if data.name is not None:
        p.name = data.name.strip()
    if data.unit is not None:
        p.unit = data.unit.strip()
    if data.description is not None:
        p.description = data.description
    p.updated_at = datetime.now(timezone.utc)
    db.flush()
    return p
