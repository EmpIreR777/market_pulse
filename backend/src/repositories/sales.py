from sqlalchemy.ext.asyncio import AsyncSession

from src.models.sale import Sale
from src.repositories.base import BaseRepository


class SaleRepository(BaseRepository[Sale]):
    """Репозиторий продаж."""

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, Sale)

    async def get_by_external_id(self, external_id: str) -> Sale | None:
        return await self.get_by_field('external_id', external_id)
