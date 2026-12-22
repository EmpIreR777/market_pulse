import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, Numeric
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.models.base import Base, CreatedMixin


class InventoryLot(CreatedMixin, Base):
    """Лот остатков по закупочной цене (FIFO)."""

    __tablename__ = 'inventory_lots'

    purchase_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey('purchases.id', ondelete='CASCADE'),
        nullable=False,
    )
    product_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey('products.id', ondelete='CASCADE'),
        nullable=False,
    )
    qty_initial: Mapped[int] = mapped_column(nullable=False)
    qty_remaining: Mapped[int] = mapped_column(nullable=False)
    unit_price: Mapped[int] = mapped_column(nullable=False)
    purchase_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    purchase = relationship('Purchase', lazy='selectin')
    product = relationship('Product', lazy='selectin')
