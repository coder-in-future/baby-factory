import enum
from datetime import datetime

from sqlalchemy import DateTime, Enum as SAEnum, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class MovementType(str, enum.Enum):
    ADJUSTMENT_IN = "adjustment_in"
    ADJUSTMENT_OUT = "adjustment_out"
    PRODUCTION_OUTPUT = "production_output"
    SALE = "sale"


class InventoryBalance(Base):
    """Current quantity per product (fast reads; movements table is the audit trail)."""

    __tablename__ = "inventory_balances"

    product_id: Mapped[int] = mapped_column(ForeignKey("products.id", ondelete="CASCADE"), primary_key=True)
    quantity: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    product = relationship("Product", back_populates="inventory_balance")


class InventoryMovement(Base):
    """Every stock change with timestamp — powers time-based inventory analytics."""

    __tablename__ = "inventory_movements"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id", ondelete="CASCADE"), index=True)
    quantity_delta: Mapped[int] = mapped_column(Integer, nullable=False)  # positive = in, negative = out
    movement_type: Mapped[MovementType] = mapped_column(
        SAEnum(MovementType, values_callable=lambda m: [e.value for e in m], native_enum=False),
        nullable=False,
    )
    reference_id: Mapped[int | None] = mapped_column(Integer, nullable=True)  # batch id or sale id
    note: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), index=True)

    product = relationship("Product", back_populates="movements")
