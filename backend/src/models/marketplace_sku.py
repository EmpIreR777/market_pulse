import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.models.base import Base, CreatedMixin


class MarketplaceSku(CreatedMixin, Base):
    """SKU товара на маркетплейсе (Ozon/WB)."""

    __tablename__ = 'marketplace_skus'

    product_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey('products.id', ondelete='CASCADE'),
        nullable=False,
    )
    marketplace: Mapped[str] = mapped_column(String(32), nullable=False)
    external_sku: Mapped[str] = mapped_column(String(128), nullable=False)

    product = relationship('Product', lazy='selectin')

    __table_args__ = (
        UniqueConstraint('marketplace', 'external_sku', name='uq_marketplace_skus_marketplace_external_sku'),
    )
