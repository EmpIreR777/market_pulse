# market_pulse

Прототип управленческой аналитики EXPIM: закупки, продажи, FIFO-себестоимость, остатки, выручка/расходы/прибыль/маржинальность, фильтр по периоду, детализация, добавление поступления/продажи.

## Стек

- **Backend:** Python 3.14, FastAPI, SQLAlchemy 2 (async, asyncpg), Alembic, Pydantic 2, uv.
- **Frontend:** Next.js + React + Tailwind 4.
- **Инфраструктура:** Docker Compose, Postgres 16.

## Структура репозитория

```
backend/        # FastAPI бэкенд (src/models, src/schemas, src/repositories, src/services, src/routers, alembic)
frontend/       # Next.js фронтенд (App Router, React, Tailwind 4)
docker-compose.dev.yml   # инфраструктура: db, backend, frontend
Makefile        # make up / down / logs / clean
```

## Запуск

```bash
make up          # поднимает db + api + web
make down        # останавливает сервисы
make clean       # удаляет volumenы БД
```

Фронтенд запускается в режиме Next.js dev server: изменения в `frontend/src` и `frontend/public` подхватываются автоматически. Пересборка образа нужна при изменении зависимостей или Dockerfile.

После `make up`:
- API: `http://localhost:8000` (префикс `/api/v1`)
- Фронтенд: `http://localhost:3000`
- Health: `GET http://localhost:8000/health`

## Применение сидов (вручную, после make up)

```bash
docker compose -f docker-compose.dev.yml exec api python /backend/scripts/apply_seed.py
```

## Статус по эпикам

| Эпик | Название | Статус |
|------|----------|--------|
| 0 | Подготовка | ✅ завершён |
| 1 | Инфраструктура | ⬜ |
| 2 | БД (модели + миграции) | ⬜ |
| 3 | Бэкэнд: структура проекта | ⬜ |
| 4 | FIFO и бизнес-логика | ⬜ |
| 5 | API | ⬜ |
| 6 | Фронтенд | ⬜ |
| 7 | Документация | ⬜ |
| 8 | Проверка и упаковка | ⬜ |

Порядок продолжения: каждый эпик — отдельная фича-ветка от `develop` (`feature/epic-N-...`), PR в `develop` после завершения, финальный PR `develop → main`.
