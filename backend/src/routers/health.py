from fastapi import APIRouter
from sqlalchemy import text

from src.core.db import engine

router = APIRouter(tags=['health'])


@router.get('/health')
async def health() -> dict[str, str]:
    """Liveness: процесс жив (без обращения к зависимостям)."""
    return {'status': 'ok'}


@router.get('/health/full')
async def health_full() -> dict[str, str]:
    """Readiness: проверяем connectivity к БД. Redis/RabbitMQ добавятся в своих эпиках."""
    async with engine.connect() as connection:
        await connection.execute(text('SELECT 1'))
    return {'status': 'ok', 'database': 'ok'}
