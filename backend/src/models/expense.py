import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Index, Integer, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.models.base import Base, CreatedMixin


class Expense(CreatedMixin, Base):
    """Расходы по продаже (комиссия, логистика, реклама)."""

    __tablename__ = 'expenses'

    sale_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey('sales.id', ondelete='CASCADE'),
        nullable=False,
    )
    marketplace: Mapped[str] = mapped_column(String(32), nullable=False)
    product_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey('products.id', ondelete='CASCADE'),
        nullable=False,
    )
    commission: Mapped[int] = mapped_column(nullable=False)
    logistics: Mapped[int] = mapped_column(nullable=False)
    advertising: Mapped[int] = mapped_column(nullable=False)
    external_id: Mapped[str] = mapped_column(String(128), unique=True, nullable=False)

    sale = relationship('Sale', lazy='selectin')
    product = relationship('Product', lazy='selectin')

    __table_args__ = (
        Index('ix_expenses_sale_id', 'sale_id'),
    )
