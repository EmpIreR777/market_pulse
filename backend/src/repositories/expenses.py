from datetime import datetime
from typing import Any

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.models.expense import Expense
from src.models.sale import Sale
from src.repositories.base import BaseRepository


class ExpenseRepository(BaseRepository[Expense]):
    """Репозиторий расходов."""

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, Expense)

    async def get_by_external_id(self, external_id: str) -> Expense | None:
        return await self.get_by_field('external_id', external_id)

    async def get_multi_by_sale_period(
        self,
        page: int,
        page_size: int,
        from_date: datetime | None,
        to_date: datetime | None,
    ) -> dict[str, Any]:
        statement = select(Expense).join(Sale, Expense.sale_id == Sale.id)
        if from_date is not None:
            statement = statement.where(Sale.sale_date >= from_date)
        if to_date is not None:
            statement = statement.where(Sale.sale_date <= to_date)

        total = (
            await self.session.execute(
                select(func.count()).select_from(statement.subquery()),
            )
        ).scalar_one()
        statement = statement.order_by(Sale.sale_date, Expense.id).offset((page - 1) * page_size).limit(page_size)
        items = list((await self.session.execute(statement)).scalars().all())
        return {
            'items': items,
            'total': total,
            'page': page,
            'page_size': page_size,
        }
