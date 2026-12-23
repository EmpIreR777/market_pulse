from datetime import datetime
from typing import Any, Generic, TypeVar

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.models.base import Base

ModelType = TypeVar('ModelType', bound=Base)


class BaseRepository(Generic[ModelType]):  # noqa: UP046
    """Базовый репозиторий с CRUD-операциями для SQLAlchemy 2 моделей."""

    def __init__(self, session: AsyncSession, model: type[ModelType]) -> None:
        self.session = session
        self.model = model

    async def get(self, obj_id: Any) -> ModelType | None:
        result = await self.session.execute(select(self.model).where(self.model.id == obj_id))
        return result.scalar_one_or_none()

    async def get_multi(self, skip: int = 0, limit: int = 100) -> list[ModelType]:
        result = await self.session.execute(select(self.model).offset(skip).limit(limit))
        return list(result.scalars().all())

    async def get_multi_paginated(
        self,
        page: int = 1,
        page_size: int = 100,
        from_date: datetime | None = None,
        to_date: datetime | None = None,
        date_column: str | None = None,
    ) -> dict[str, Any]:
        offset = (page - 1) * page_size
        stmt = select(self.model)
        if date_column is not None:
            column = getattr(self.model, date_column)
            if from_date is not None:
                stmt = stmt.where(column >= from_date)
            if to_date is not None:
                stmt = stmt.where(column <= to_date)
        result = await self.session.execute(stmt.offset(offset).limit(page_size))
        items = list(result.scalars().all())
        total_stmt = select(func.count()).select_from(self.model)
        if date_column is not None:
            column = getattr(self.model, date_column)
            if from_date is not None:
                total_stmt = total_stmt.where(column >= from_date)
            if to_date is not None:
                total_stmt = total_stmt.where(column <= to_date)
        total_result = await self.session.execute(total_stmt)
        total = total_result.scalar_one()
        return {
            'items': items,
            'total': total,
            'page': page,
            'page_size': page_size,
        }

    async def create(self, **data: Any) -> ModelType:
        obj = self.model(**data)
        self.session.add(obj)
        await self.session.flush()
        await self.session.refresh(obj)
        return obj

    async def update(self, obj_id: Any, **data: Any) -> ModelType | None:
        obj = await self.get(obj_id)
        if obj is None:
            return None
        for key, value in data.items():
            setattr(obj, key, value)
        await self.session.flush()
        await self.session.refresh(obj)
        return obj

    async def delete(self, obj_id: Any) -> bool:
        obj = await self.get(obj_id)
        if obj is None:
            return False
        await self.session.delete(obj)
        await self.session.flush()
        return True

    async def get_by_field(self, field: str, value: Any) -> ModelType | None:
        column = getattr(self.model, field)
        result = await self.session.execute(select(self.model).where(column == value))
        return result.scalar_one_or_none()
