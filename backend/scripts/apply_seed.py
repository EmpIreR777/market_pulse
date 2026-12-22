"""Применяет backend/scripts/seed.sql в БД (idempotent, ON CONFLICT).

Запускается вручную после `make up`:
    docker compose -f docker-compose.dev.yml exec api python /backend/scripts/apply_seed.py
"""

import logging
from pathlib import Path

import psycopg2

from src.core.config import settings

logger = logging.getLogger(__name__)

SEED_PATH = Path(__file__).resolve().parent.parent / 'scripts' / 'seed.sql'


def apply_seed() -> None:
    """Выполняет seed.sql в БД с помощью sync-движка psycopg2."""
    sync_url = settings.SQLALCHEMY_SYNC_DB_URL.replace('+psycopg2', '')
    conn = psycopg2.connect(sync_url)

    try:
        with conn:
            with conn.cursor() as cur:
                sql = SEED_PATH.read_text(encoding='utf-8')
                cur.execute(sql)
        logger.info('✅ Seed применён успешно из %s', SEED_PATH)
    except Exception as e:
        logger.error('❌ Ошибка при применении seed: %s', e)
        raise
    finally:
        conn.close()


if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(name)s - %(message)s')
    logger.info('🚀 Начинаю применение seed...')
    apply_seed()
    logger.info('✅ Seed применён!')
