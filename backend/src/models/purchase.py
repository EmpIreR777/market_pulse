import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Index, Numeric, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.models.base import Base, TimestampMixin


class Purchase(TimestampMixin, Base):
    """Поступление товара."""

    __tablename__ = 'purchases'

    product_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey('products.id', ondelete='CASCADE'),
        nullable=False,
    )
    purchase_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    qty: Mapped[int] = mapped_column(nullable=False)
    price: Mapped[int] = mapped_column(nullable=False)
    external_id: Mapped[str] = mapped_column(String(128), unique=True, nullable=False)

    product = relationship('Product', lazy='selectin')

    __table_args__ = (
        Index('ix_purchases_product_id_purchase_date', 'product_id', 'purchase_date'),
    )
