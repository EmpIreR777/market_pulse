from sqlalchemy.ext.asyncio import AsyncSession

from src.models.purchase import Purchase
from src.repositories.base import BaseRepository


class PurchaseRepository(BaseRepository[Purchase]):
    """Репозиторий поступлений."""

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, Purchase)

    async def get_by_external_id(self, external_id: str) -> Purchase | None:
        return await self.get_by_field('external_id', external_id)
