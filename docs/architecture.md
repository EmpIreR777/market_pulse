# docs/architecture.md

# Архитектура market_pulse (EXPIM)

## 1. Слойная схема приложения

```mermaid
flowchart TD
    Client[Клиент / браузер / API-клиент] -->|HTTP| Router[(routers — HTTP слой)]
    Router -->|вызов сервиса| Service[(services — бизнес-логика)]
    Service -->|UnitOfWork / запрос| Repository[(repositories — доступ к БД)]
    Repository -->|async SQLAlchemy 2 / asyncpg| DB[(PostgreSQL 16)]
    Repository -.->|SELECT / INSERT / UPDATE| DB
```

**Поток запроса:** `Client → routers → services → repositories → PostgreSQL`.
- `routers` — валидация Pydantic schemas, вызов сервиса, HTTP-ответ. Без бизнес-логики и прямого SQL. Schemas (`schemas/`) описывают входные/выходные модели (`Create`, `Response`) и используются в `response_model`.
- `services` — сценарии домена (FIFO, аналитика, отчёты). Не знают про HTTP, не импортируют `routers`.
- `repositories` — только async-доступ к БД (`select()` в стиле SQLAlchemy 2.0). Без доменных правил.

## 2. Схема Docker-сервисов

```mermaid
graph LR
    subgraph app_network [app-network (bridge)]
        db[(market_pulse-db<br/>postgres:16-alpine<br/>5432:5432)]
        api[market_pulse-api<br/>uvicorn src.app:app<br/>8000:8000]
        web[market_pulse-web<br/>Next.js / фронтенд<br/>3000:3000]
    end

    api <-->|asyncpg / SQLAlchemy 2| db
    web -->|HTTP /api/v1| api
```

Сервисы: **db** (PostgreSQL 16), **api** (FastAPI + uvicorn), **web** (фронтенд). Связь только `api ↔ db` и `web → api`. Нет Celery, RabbitMQ, Redis, auth-сервиса.

## 3. Взаимодействие компонентов (последовательность)

```mermaid
sequenceDiagram
    participant C as Клиент
    participant R as routers (HTTP)
    participant S as services (бизнес-логика)
    participant Re as repositories (БД)
    participant DB as PostgreSQL

    C->>R: HTTP запрос (например POST /api/v1/sales)
    R->>S: вызов метода сервиса через Depends (UoW)
    S->>Re: создание сущности / FIFO списание
    Re->>DB: INSERT / SELECT (asyncpg)
    DB-->>Re: результат
    Re-->>S: ORM-объекты
    S-->>R: доменная модель / результат
    R-->>C: HTTP-ответ (Pydantic response_model)
```

## 4. Обоснование технических решений

### Почему FastAPI + SQLAlchemy 2 + Alembic + Pydantic 2

- **FastAPI** — высокая производительность (ASGI), встроенная валидация и OpenAPI-документация, нативная поддержка `async/await`, минимальный оверхед для REST-API отчётности.
- **SQLAlchemy 2.0 (async)** — стиль 2.0 (`Mapped[]` / `mapped_column`), асинхронный драйвер `asyncpg`, типизированные модели, поддержка UUID и `gen_random_uuid()`.
- **Alembic** — версионирование схемы БД, autogenerate миграций, поддержка `downgrade`, применение при старте (`alembic upgrade head`).
- **Pydantic 2** — строгая валидация входных/выходных схем, генерация JSON-схем, бышая serialisation, совместимость с SQLAlchemy ORM-объектами.

### Почему три слоя (routers → services → repositories)

- Разделение ответственности: HTTP-торчков не содержит бизнес-правил, сервисы не знают про транспорт, репозитории не содержат доменной логики.
- Легко тестировать: сервисы покрываются unit-тестами с моками репозиториев; репозитории — интеграционными тестами на PostgreSQL.
- Легко расширять: новый маркетплейс или сущность добавляется парочкой файлов в respective слоях без переработки основы (см. `docs/extensibility.md`).

### Почему без Celery / RabbitMQ / Redis / auth

- **Celery / RabbitMQ / Redis** — не требуются: отчёты и FIFO-списание выполняются синхронно в рамках HTTP-запроса, нет фоновых задач и кэширования.
- **Auth / JWT** — в текущем объёме ТЗ не предусмотрена аутентификация/авторизация; API открыт внутри внутренней сети. Добавление auth планируется как отдельное улучшение, но не входит в Эпики 3–6.

## 5. Стек

| Слой | Инструмент |
|------|------------|
| Язык | Python 3.14 |
| Web-фреймворк | FastAPI |
| ORM / БД | SQLAlchemy 2.0 (async) + asyncpg + PostgreSQL 16 |
| Миграции | Alembic |
| Схемы / валидация | Pydantic 2 |
| Конфигурация | pydantic-settings (.env) |
| Линтинг / типы | ruff + mypy (strict) |
| Тесты | pytest + pytest-asyncio + pytest-cov |
| Фронтенд | Next.js (см. `frontend/`) |
| Инфраструктура | Docker + docker-compose.dev.yml |
