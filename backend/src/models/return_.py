import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.models.base import Base, CreatedMixin


class Return(CreatedMixin, Base):
    """Возврат товара по продаже."""

    __tablename__ = 'returns'

    sale_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey('sales.id', ondelete='CASCADE'),
        nullable=False,
    )
    return_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    qty: Mapped[int] = mapped_column(nullable=False)
    reason: Mapped[str] = mapped_column(String(255), nullable=False)
    external_id: Mapped[str] = mapped_column(String(128), unique=True, nullable=False)

    sale = relationship('Sale', lazy='selectin')
