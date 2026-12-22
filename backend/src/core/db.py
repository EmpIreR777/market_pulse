from collections.abc import AsyncIterator

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from src.core.config import settings

# Async-движок на asyncpg. Подключается лениво — импорт модуля не открывает соединение.
engine = create_async_engine(
    settings.SQLALCHEMY_DB_URL,
    pool_pre_ping=True,
    echo=False,
)

# expire_on_commit=False — объекты остаются читаемыми после commit (стандарт для async-сервисов).
async_session_factory = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)


async def get_db() -> AsyncIterator[AsyncSession]:
    """DI-провайдер сессии БД: одна сессия на HTTP-запрос."""
    async with async_session_factory() as session:
        yield session
