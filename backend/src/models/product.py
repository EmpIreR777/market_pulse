from datetime import datetime

from sqlalchemy import DateTime, String
from sqlalchemy.orm import Mapped, mapped_column

from src.models.base import Base, CreatedMixin


class Product(CreatedMixin, Base):
    """Товар (каталог)."""

    __tablename__ = 'products'

    name: Mapped[str] = mapped_column(String(255), nullable=False)
