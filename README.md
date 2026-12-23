# market_pulse (EXPIM)

Прототип управленческой аналитики для товарного бизнеса: закупки, продажи, FIFO-себестоимость, остатки, выручка/расходы/прибыль/маржинальность, фильтр по периоду, детализация, добавление поступления/продажи.

## Превью

![preview](./preview.gif)

### Задание №1 — Архитектура и структура данных
Проектирование основы системы для товарного учёта и финансовой аналитики: сущности, схема БД, связь поступлений/товаров/продаж/финансовых операций, интеграция с API Ozon и WB, расширяемость под новые модули.

**Описание:** [`docs/architecture.md`](docs/architecture.md) — трёхслойная архитектура (`routers → services → repositories`), Docker-сервисы, обоснование стека.

**Схема БД:** [`docs/db_schema.md`](docs/db_schema.md) — DDL всех таблиц, индексы, внешние ключи, ER-диаграмма, соответствие SQLAlchemy-моделям.

**Расширяемость:** [`docs/extensibility.md`](docs/extensibility.md) — как подключить новый модуль и новый маркетплейс без переработки основы.

### Задание №2 — Разработка работающего прототипа
Веб-интерфейс управленческой аналитики на тестовых данных: просмотр поступлений и продаж, расчёт себестоимости по FIFO, остатки и их стоимость, выручка/расходы/прибыль/маржинальность, показатели по товарам и маркетплейсам, фильтр по периоду, детализация расчётов, добавление поступления/продажи с автоматическим пересчётом.

**Бэкенд:** [`backend/README.md`](backend/README.md) — FastAPI, SQLAlchemy 2 async, Alembic, Pydantic 2, структура, env, запуск, тесты, API-эндпоинты.

**Фронтенд:** [`frontend/README.md`](frontend/README.md) — Next.js + React + Tailwind 4, дизайн-система нео-брутализм, структура, env, запуск, API-клиент.

**Отчётный SQL-запрос:** [`reporting_query.sql`](reporting_query.sql) — один SQL-запрос для формирования отчётности (выручка, себестоимость FIFO, расходы, прибыль, маржинальность, остатки), параметры `:from_date` / `:to_date`. Полный текст запроса — в [`docs/reporting_query.md`](docs/reporting_query.md).

### Задание №3 — Развитие системы и эксплуатация
Ответы на вопросы по интеграциям, производительности, стабильности, работе с ИИ и самостоятельной постановке задач.

**Описание:** [`docs/answers_part3.md`](docs/answers_part3.md) — автополучение из Ozon/WB, идемпотентность, изменения за предыдущий период, контроль полноты, ускорение отчёта, тестирование, CI/CD, обновления, откат, предотвращение некорректных показателей, инструменты ИИ, улучшения.


## Стек

| Слой | Инструмент |
|------|------------|
| Бэкенд | Python 3.14, FastAPI, SQLAlchemy 2 (async, asyncpg), Alembic, Pydantic 2, uv |
| Фронтенд | Next.js + React + Tailwind 4 |
| База данных | PostgreSQL 16 |
| Инфраструктура | Docker Compose |
| Тесты | pytest + pytest-asyncio |

Порты: API — 8000, фронтенд — 3000, префикс API — `/api/v1`.

## Структура репозитория

```
market_pulse/
├── README.md                      # этот файл
├── preview.gif                    # превью интерфейса
├── reporting_query.sql            # отчётный SQL-запрос (задание №2)
├── .env                           # локальные переменные окружения (не коммитится)
├── .env.example                   # пример .env
├── docker-compose.dev.yml         # инфраструктура: db, backend, frontend
├── Makefile                       # make up / down / logs / clean / seed / seed-3months
├── docs/                          # документация по 3 задачам ТЗ
│   ├── architecture.md            # задание №1 — архитектура
│   ├── db_schema.md               # задание №1 — схема БД
│   ├── extensibility.md           # задание №1 — расширяемость
│   ├── reporting_query.md         # задание №2 — отчётный SQL
│   ├── answers_part3.md           # задание №3 — ответы
│   └── integrations.md            # интеграции с Ozon / WB
├── backend/                       # FastAPI бэкенд
│   ├── README.md
│   ├── src/                       # models, schemas, repositories, services, routers
│   ├── alembic/                   # миграции
│   ├── scripts/                   # apply_seed.py, apply_seed_3months.py, seed.sql, seed_3months.sql
│   └── tests/
└── frontend/                      # Next.js фронтенд
    ├── README.md
    └── src/
```

## Быстрый запуск

```bash
# 1. Скопировать переменные окружения
cp .env.example .env

Затем поднимите инфраструктуру одним из способов:

Через Make:
```bash
make up
```

Или напрямую через Docker Compose:
```bash
docker compose -f docker-compose.dev.yml up --build -d
```

При запуске бэкенда `entrypoint.sh` автоматически применяет миграции и загружает тестовые данные по ТЗ (`backend/scripts/apply_seed.py`). Дополнительные шаги не нужны.

Открыть приложение:

```text
# API:  http://localhost:8000/docs
# Фронтенд: http://localhost:3000
```

## Загрузка тестовых данных в базу

Тестовые данные по ТЗ (задание №2) загружаются автоматически после миграций через `entrypoint.sh` при старте контейнера бэкенда (скрипт `backend/scripts/apply_seed.py`).

При необходимости можно перезагрузить вручную:

```bash
make seed
```

Или напрямую:

```bash
docker compose -f docker-compose.dev.yml exec backend python /backend/scripts/apply_seed.py
```

### Данные за 3 месяца (октябрь–декабрь 2026)

Большой набор: 6 товаров, SKU на Ozon и WB, поступления, продажи, возвраты, расходы, FIFO-списания:

```bash
make seed-3months
```

Или напрямую:

```bash
docker compose -f docker-compose.dev.yml exec backend bash -c "PYTHONPATH=/backend python /backend/scripts/apply_seed_3months.py seed_3months.sql"
```

Оба скрипта идемпотентны (`ON CONFLICT DO NOTHING`), безопасны для повторного запуска.

## Makefile

Добавлены цели для загрузки тестовых данных:

| Команда | Действие |
|---------|----------|
| `make up` | Поднять инфраструктуру (db, backend, frontend) |
| `make down` | Остановить контейнеры |
| `make logs` | Посмотреть логи |
| `make clean` | Остановить и удалить volumen БД |
| `make seed` | Загрузить тестовые данные по ТЗ (seed.sql) |
| `make seed-3months` | Загрузить данные за 3 месяца (seed_3months.sql) |

## Остановка и очистка

```bash
make down          # остановить контейнеры
make clean         # остановить и удалить volumen БД
```

## Единство кодовой базы и CI

Проект ведётся в одной кодовой базе (monorepo): бэкенд, фронтенд, инфраструктура, документация и тесты в одном репозитории. При загрузке контейнера бэкенда (`entrypoint.sh`) выполняются Alembic-миграции (`alembic upgrade head`) и автоматическая загрузка тестовых сид-данных (`backend/scripts/apply_seed.py`), после чего приложение готово к работе без дополнительных ручных шагов.

CI- проверки на каждый PR: `make lint` (ruff), `make mypy` (strict), `uv run pytest`, применение и откат Alembic-миграций, сборка Docker-образа и health-check контейнеров.
