import logging
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from src.core.config import settings
from src.core.db import engine
from src.core.exception_handlers import register_exception_handlers
from src.core.logging import setup_logging
from src.core.middleware import RequestContextMiddleware
from src.core.redis_client import redis_client
from src.routers import router as api_router

setup_logging()

logger = logging.getLogger(__name__)


async def _check_database() -> None:
    """Fail-fast проверка БД на старте: без неё приложение не имеет смысла."""
    async with engine.connect() as connection:
        await connection.execute(text('SELECT 1'))


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncGenerator[None]:
    await _check_database()
    logger.info('Application started, database connection ok')
    # Ping Redis фиксирует готовность Pub/Sub-канала (WebSocket-события зависят от него).
    await redis_client.ping()
    logger.info('Redis connection ok')
    yield
    await engine.dispose()
    await redis_client.close()
    logger.info('Application stopped')


app = FastAPI(
    version=settings.API_VERSION,
    title=settings.API_TITLE,
    description=settings.API_DESCRIPTION,
    lifespan=lifespan,
)

# CORS добавляем первым, RequestContextMiddleware вторым → он оказывается внешним
# (как в исходном варианте с @app.middleware) и оборачивает обработку целиком.
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*'],
)
app.add_middleware(RequestContextMiddleware)

register_exception_handlers(app)

app.include_router(api_router)
