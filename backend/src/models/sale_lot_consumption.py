import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, Numeric
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.models.base import Base, CreatedMixin


class SaleLotConsumption(CreatedMixin, Base):
    """FIFO-списание лота при продаже."""

    __tablename__ = 'sale_lot_consumptions'

    sale_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey('sales.id', ondelete='CASCADE'),
        nullable=False,
    )
    lot_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey('inventory_lots.id', ondelete='CASCADE'),
        nullable=False,
    )
    qty: Mapped[int] = mapped_column(nullable=False)
    unit_price: Mapped[int] = mapped_column(nullable=False)
    cost: Mapped[int] = mapped_column(nullable=False)

    sale = relationship('Sale', lazy='selectin')
    lot = relationship('InventoryLot', lazy='selectin')
