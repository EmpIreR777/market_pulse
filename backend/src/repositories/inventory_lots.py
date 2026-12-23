from datetime import datetime
from typing import Any
from uuid import UUID

from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from src.models.inventory_lot import InventoryLot
from src.models.product import Product
from src.models.sale import Sale
from src.models.sale_lot_consumption import SaleLotConsumption
from src.repositories.base import BaseRepository


class InventoryLotRepository(BaseRepository[InventoryLot]):
    """Репозиторий лотов остатков (FIFO)."""

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, InventoryLot)

    async def get_available_for_product(
        self,
        product_id: UUID,
    ) -> list[InventoryLot]:
        """Получить лоты товара с остатком, отсортированные по purchase_date, id (FIFO)."""
        result = await self.session.execute(
            select(InventoryLot)
            .where(InventoryLot.product_id == product_id)
            .where(InventoryLot.qty_remaining > 0)
            .order_by(InventoryLot.purchase_date, InventoryLot.id),
        )
        return list(result.scalars().all())

    async def get_snapshot(self, as_of_date: datetime | None = None) -> list[tuple[Any, ...]]:
        if as_of_date is None:
            statement = select(
                InventoryLot.id,
                InventoryLot.product_id,
                Product.name.label('product_name'),
                InventoryLot.purchase_date,
                InventoryLot.qty_initial,
                InventoryLot.qty_remaining,
                InventoryLot.unit_price,
            )
        else:
            consumed = (
                select(
                    SaleLotConsumption.lot_id,
                    func.sum(SaleLotConsumption.qty).label('qty_sold'),
                )
                .join(Sale, Sale.id == SaleLotConsumption.sale_id)
                .where(Sale.sale_date <= as_of_date)
                .group_by(SaleLotConsumption.lot_id)
                .subquery()
            )
            qty_remaining = InventoryLot.qty_initial - func.coalesce(consumed.c.qty_sold, 0)
            statement = select(
                InventoryLot.id,
                InventoryLot.product_id,
                Product.name.label('product_name'),
                InventoryLot.purchase_date,
                InventoryLot.qty_initial,
                qty_remaining.label('qty_remaining'),
                InventoryLot.unit_price,
            ).outerjoin(consumed, consumed.c.lot_id == InventoryLot.id)
            statement = statement.where(InventoryLot.purchase_date <= as_of_date)

        statement = statement.join(Product, Product.id == InventoryLot.product_id).order_by(
            Product.name, InventoryLot.purchase_date, InventoryLot.id
        )
        result = await self.session.execute(statement)
        return [tuple(row) for row in result.all()]

    async def update_qty_remaining(self, lot_id: UUID, qty_remaining: int) -> None:
        """Обновить qty_remaining у лота."""
        await self.session.execute(
            update(InventoryLot).where(InventoryLot.id == lot_id).values(qty_remaining=qty_remaining),
        )

    async def reset_qty_remaining_for_product(self, product_id: UUID) -> None:
        """Сбросить qty_remaining = qty_initial для всех лотов товара."""
        await self.session.execute(
            update(InventoryLot)
            .where(InventoryLot.product_id == product_id)
            .values(qty_remaining=InventoryLot.qty_initial),
        )
