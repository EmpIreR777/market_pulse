# Backend — market_pulse / EXPIM

Бэкенд сервиса управленческой аналитики EXPIM: закупки, продажи, FIFO-себестоимость, остатки, выручка/расходы/прибыль/маржинальность, фильтр по периоду, детализация, добавление поступления/продажи.

## Стек

- Python 3.14, FastAPI, SQLAlchemy 2 (async, asyncpg), Alembic, Pydantic 2, pydantic-settings, uv
- PostgreSQL 16
- pytest, pytest-asyncio, pytest-cov (тесты)
- ruff (линтер), mypy (strict)

Без Celery, RabbitMQ, Redis, auth/JWT, Whisper, LLM, Sheets, Telegram, Sentry.

## Архитектура

Три слоя: `routers → services → repositories`.

- `routers/` — HTTP, валидация Pydantic, `response_model`.
- `services/` — бизнес-логика (FIFO, аналитика), не знают про HTTP.
- `repositories/` — async-доступ к БД, SQLAlchemy 2.0 `select()`.
- `uow.py` — Unit of Work.

## Структура

```
backend/
├── src/
│   ├── app.py
│   ├── core/          # config, db, logging, exceptions
│   ├── models/        # SQLAlchemy модели
│   ├── schemas/       # Pydantic-схемы
│   ├── repositories/  # async репозитории
│   ├── services/      # fifo, purchases, sales, analytics
│   ├── uow.py         # Unit of Work
│   └── routers/       # health, v1 (purchases, sales, expenses, analytics)
├── alembic/           # миграции
├── scripts/
│   ├── apply_seed.py  # применяет seed.sql
│   └── seed.sql       # тестовые данные
├── tests/
├── Dockerfile
├── entrypoint.sh
├── alembic.ini
├── pyproject.toml
├── uv.lock
└── README.md
```

## Переменные окружения

Все настройки из корневого `.env` (в `.gitignore`, не коммитится). Шаблон — корневой `.env.example`.

| Переменная | Пример |
|---|---|
| `POSTGRES_HOST` | `localhost` / `backend-db` |
| `POSTGRES_PORT` | `5432` |
| `POSTGRES_USER` | `postgres` |
| `POSTGRES_PASSWORD` | `postgres` |
| `POSTGRES_DB` | `market_pulse` |

## Запуск

Локально:
```bash
uv sync
make alembic-up
uv run uvicorn src.app:app --reload --host 0.0.0.0 --port 8000
```

Docker:
```bash
make up          # db + api + web
make down
make clean
```

После `make up`:
- API: `http://localhost:8000`
- Health: `GET http://localhost:8000/health`

Применение сидов (вручную, после `make up`):
```bash
docker compose -f docker-compose.dev.yml exec api python /backend/scripts/apply_seed.py
```

## Тесты и линтер

```bash
uv run pytest
make lint
make mypy
```

## API (префикс `/api/v1`)

- `GET /health`
- `GET /purchases`, `POST /purchases`
- `GET /sales`, `POST /sales`
- `GET /expenses`
- `GET /analytics/summary`
- `GET /analytics/products`
- `GET /analytics/marketplaces`
- `GET /analytics/inventory`
- `GET /analytics/detail`
