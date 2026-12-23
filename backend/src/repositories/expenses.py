from sqlalchemy.ext.asyncio import AsyncSession

from src.models.expense import Expense
from src.repositories.base import BaseRepository


class ExpenseRepository(BaseRepository[Expense]):
    """Репозиторий расходов."""

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, Expense)

    async def get_by_external_id(self, external_id: str) -> Expense | None:
        return await self.get_by_field('external_id', external_id)
