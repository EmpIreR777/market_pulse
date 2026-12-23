from collections.abc import AsyncGenerator

from src.uow import UnitOfWork


async def get_uow_dep() -> AsyncGenerator[UnitOfWork]:
    """DI-провайдер UnitOfWork: одна сессия на HTTP-запрос."""
    async with UnitOfWork() as uow:
        yield uow
