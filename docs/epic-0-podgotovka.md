# docs/epic-0-podgotovka.md

## Эпик 0 — Подготовка

**Ветка:** `feature/epic-0-podgotovka` (от `develop`)

**Ссылка на PR:** — (будет создана пользователем)

### Задачи

- [x] 1. Переименовать `here_listen` → `market_pulse` во всех файлах (pyproject, docker-compose, .env{.example,.dev}, core/config.py, container names, AGENT.md).
- [x] 2. Переписать `backend/AGENT.md` под EXPIM: стек FastAPI + SQLAlchemy 2 (async) + Alembic + Pydantic 2 + uv, три слоя `routers → services → repositories`, без Celery/RabbitMQ/Redis/auth/JWT/интеграций.
- [x] 3. Переписать `frontend/AGENT.md` под EXPIM: Next.js + React + Tailwind 4 (не Vue/Vite), нео-брутализм без изменений, убрать ссылки на Vue 3/Vite/Pinia.
- [x] 4. Удалить из `docker-compose.dev.yml`: `celery-worker`, `rabbitmq`, `redis` сервисы и их卷умы.
- [x] 5. Из бэкенда убрать неиспользуемые для EXPIM: auth/JWT, Whisper, LLM, Sheets, Telegram, Sentry.
- [x] 6. Исправить `backend/src/models/__init__.py` — убрать импорты несуществующих модулей (оставить `base`, `user`).
- [x] 7. Создать `backend/scripts/seed.sql` с тестовыми данными из ТЗ EXPIM.
- [x] 8. Обновить корневой `README.md`: стек, запуск (`make up`/`make down`), что сделано, что нет, порядок продолжения.
- [x] 9. Актуализировать `.env.example` под market_pulse.
- [x] 10. Скопировать корневой `.env.example` → `.env` (все креды тянутся из `.env`; `.env` в `.gitignore`, не коммитится).
- [x] 11. Проверить `Makefile` (корневой и backend): команды совпадают с сервисами `db`, `api`, `web` и портами.

### Критерии готовности

- [x] `make up` поднимает db+api+web
- [x] `/health` отвечает
- [x] Фронт открывается

### Проверено

- `GET http://localhost:8000/health` → `{"status":"ok"}`
- `GET http://localhost:8000/health/full` → `{"status":"ok","database":"ok"}`
- `http://localhost:3000` — фронтенд открывается

### Измененные файлы

- `PLAN.md` (создан)
- `README.md` (обновлен)
- `backend/AGENT.md` (переписан)
- `backend/Dockerfile` (исправлен `COPY alembic`)
- `backend/pyproject.toml` (переименование, убраны redis/sentry-sdk)
- `backend/src/app.py` (убран Redis из lifespan)
- `backend/src/core/config.py` (убраны неиспользуемые настройки, переименование)
- `backend/src/core/logging.py` (убраны LOG_LEVEL, SENTRY_DSN)
- `backend/src/models/__init__.py` (исправлены битые импорты)
- `backend/scripts/apply_seed.py` (создан)
- `backend/scripts/seed.sql` (создан)
- `docker-compose.dev.yml` (убраны celery/rabbitmq/redis, переименование)
- `.env` (POSTGRES_DB=market_pulse)
- `.env.example` (POSTGRES_DB=market_pulse)
- `.env.dev` (создан, POSTGRES_DB=market_pulse)
- `frontend/AGENT.md` (переписан)
