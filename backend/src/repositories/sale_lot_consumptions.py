from uuid import UUID

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.models.sale import Sale
from src.models.sale_lot_consumption import SaleLotConsumption
from src.repositories.base import BaseRepository


class SaleLotConsumptionRepository(BaseRepository[SaleLotConsumption]):
    """Репозиторий FIFO-списаний лотов при продаже."""

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, SaleLotConsumption)

    async def delete_for_product(self, product_id: UUID) -> None:
        """Удалить все списания лота для всех продаж товара."""
        sale_ids_result = await self.session.execute(
            select(Sale.id).where(Sale.product_id == product_id),
        )
        sale_ids = [row[0] for row in sale_ids_result.all()]

        if sale_ids:
            await self.session.execute(
                delete(SaleLotConsumption).where(
                    SaleLotConsumption.sale_id.in_(sale_ids),
                ),
            )
