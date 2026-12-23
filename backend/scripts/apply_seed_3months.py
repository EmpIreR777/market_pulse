"""Применяет seed-файл в БД (idempotent, ON CONFLICT).

Запускается вручную после `make up`:
    docker compose -f docker-compose.dev.yml exec api python /backend/scripts/apply_seed_business.py

Можно указать произвольный SQL-файл:
    docker compose -f docker-compose.dev.yml exec backend python \\
        /backend/scripts/apply_seed_3months.py seed_3months.sql
"""

import logging
import sys
from pathlib import Path

import psycopg2

from src.core.config import settings

SCRIPTS_DIR = Path(__file__).resolve().parent


def apply_seed(seed_filename: str) -> None:
    """Выполняет seed-файл в БД с помощью sync-движка psycopg2."""
    seed_path = SCRIPTS_DIR / seed_filename
    if not seed_path.exists():
        raise FileNotFoundError(f'Seed-файл не найден: {seed_path}')

    sync_url = settings.SQLALCHEMY_SYNC_DB_URL.replace('+psycopg2', '')
    conn = psycopg2.connect(sync_url)

    try:
        with conn, conn.cursor() as cur:
            sql = seed_path.read_text(encoding='utf-8')
            cur.execute(sql)
        logger.info('✅ Seed применён успешно из %s', seed_path)
    except Exception as e:
        logger.error('❌ Ошибка при применении seed: %s', e)
        raise
    finally:
        conn.close()


if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(name)s - %(message)s')
    logger = logging.getLogger(__name__)

    seed_filename = sys.argv[1] if len(sys.argv) > 1 else 'seed_3months.sql'

    logger.info('🚀 Начинаю применение seed: %s', seed_filename)
    apply_seed(seed_filename)
    logger.info('✅ Seed применён!')
