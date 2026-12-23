from uuid import UUID

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from src.models.inventory_lot import InventoryLot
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
