import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Index, Numeric, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.models.base import Base, TimestampMixin


class Sale(TimestampMixin, Base):
    """Продажа товара."""

    __tablename__ = 'sales'

    product_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey('products.id', ondelete='CASCADE'),
        nullable=False,
    )
    marketplace: Mapped[str] = mapped_column(String(32), nullable=False)
    sale_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    qty: Mapped[int] = mapped_column(nullable=False)
    unit_price: Mapped[int] = mapped_column(nullable=False)
    external_id: Mapped[str] = mapped_column(String(128), unique=True, nullable=False)

    product = relationship('Product', lazy='selectin')

    __table_args__ = (
        Index('ix_sales_product_id_sale_date', 'product_id', 'sale_date'),
        Index('ix_sales_marketplace_sale_date', 'marketplace', 'sale_date'),
    )
