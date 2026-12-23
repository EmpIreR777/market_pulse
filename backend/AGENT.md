# AGENT.md — Backend (market_pulse / EXPIM)

Правила разработки **бэкенда**. Frontend-контекст здесь не нужен — он в `frontend/AGENT.md`.

---

## 0. Жёсткие правила

1. **Никаких git-операций (commit, push, merge, MR) без явного разрешения пользователя.**
   - На каждый эпик — новая ветка от `develop` (создание ветки — по подтверждению пользователя).
   - Коммиты задач внутри эпика — только после разрешения пользователя.
   - Merge Request — создаёт **только пользователь**.
2. Отметки `[x]` в `PLAN.md` и `docs/plans/*` — только после подтверждения пользователя.
3. Порядок работ — по зависимостям эпиков из `PLAN.md`.
4. Код чистый, читаемый, без дублирования (DRY). Повторение = вынести общее.
5. Новые зависимости — только из подтверждённого стека или с разрешения пользователя.

## 1. Стек backend (только он)

Python 3.14 · FastAPI · SQLAlchemy 2 (async, asyncpg) · Alembic · Pydantic 2 · pydantic-settings · uv · pytest / pytest-asyncio / pytest-cov · ruff · mypy (strict) · PostgreSQL.

Управление: `make run`, `make lint`, `make mypy`, `make alembic-rev m="..."`, `make alembic-up`, `uv run pytest`.

Без Celery, RabbitMQ, Redis, auth/JWT, Whisper, LLM, Sheets, Telegram, Sentry.

## 2. Архитектура — три слоя

```
src/routers (HTTP) → src/services (бизнес-логика) → src/repositories (БД)
```

- **routers** — валидация Pydantic, вызов сервиса, HTTP-ответ. Никакой бизнес-логики, никакого прямого SQL.
- **services** — сценарии и правила домена (FIFO, аналитика); не знают про HTTP; не импортируют `routers`.
- **repositories** — async-доступ к БД; без доменных правил.
- **core** — config, db, logging, exceptions, middleware. Не содержит бизнес-логики.
- Абстракции (ABC) — только при ≥ 2 реализациях. Одиночные — обычные классы.

## 3. Паттерны FastAPI

### Роутер
```python
# src/routers/v1/purchases.py
from fastapi import APIRouter, Depends

router = APIRouter(prefix='/purchases', tags=['purchases'])

@router.post('/', response_model=PurchaseResponse)
async def create_purchase(
    payload: PurchaseCreate,
    service: PurchaseService = Depends(get_purchase_service),
) -> PurchaseResponse:
    return await service.create_purchase(payload)
```
- Регистрация — `include_router` в `src/routers/__init__.py`; `v1` роутеры подключаются с префиксом `/api/v1` в `src/routers/v1/__init__.py`.
- Health-роутеры (без версии) остаются в `src/routers/`.
- Зависимости (`get_*_service`) — в `src/routers/deps.py`.
- Ответы — всегда `response_model` (никаких `dict` из эндпоинтов).
- Префикс API — `/api/v1` (выставляется на уровне `routers/v1/__init__.py`); теги — по домену.

### Схемы Pydantic (`src/schemas/`)
- Один модуль на все схемы EXPIM.
- Именование: `PurchaseCreate`, `PurchaseResponse`, `SaleCreate`, `AnalyticsSummary`, и т.д.
- Вход — строгая валидация; выход — `response_model`.

### Сервисы (`src/services/`)
- Один сервис = один модуль `<name>.py`; методы < ~30 строк, один уровень абстракции.
- Ошибки — кастомные исключения из `src/core/exception_handlers.py`; глобальный handler в `app.py` переводит их в HTTP-коды (400/404/409). Не пробрасывать сырые исключения наружу.
- Никаких `print` — только `logging` (JSON, с контекстом).

### Репозитории (`src/repositories/`)
- Async-методы, `select()` в стиле SQLAlchemy 2.0, типизированные возвращаемые значения.
- Пагинация — единый контракт `{items, total, page, page_size}`.
- `IntegrityError` → rollback → повторный поиск (паттерн для дублей).

## 4. Модели и миграции (SQLAlchemy 2 + Alembic)

- Модели — `src/models/`, декларативный `Base` + миксины (id UUID, created_at, updated_at).
- Стиль 2.0: `Mapped[...]` / `mapped_column(...)`, никаких устаревших `Column(...)` без нужды.
- Связи — явно, `relationship()` с `lazy` по умолчанию.
- Индексы — частью модели (`index=True`, `unique=True`); изменения моделей **всегда** с миграцией в той же задаче.
- Миграции: autogenerate + **ручная проверка** сгенерированного; downgrade — где возможно. `make alembic-rev m="..."`, `make alembic-up`.

## 5. Стиль кода (ruff + mypy strict)

- Кавычки **одинарные**, строка ≤ 120, полная типизация (аннотации везде, кроме тестов).
- Импорты: `known-first-party = ["src"]`, порядок — ruff isort.
- **Не добавлять `from __future__ import annotations` без нужды.** Проект на Python ≥ 3.14 — `X | Y` (PEP 604) и forward-references работают нативно (аннотации ленивые, PEP 649). Импорт допустим только при реальной необходимости (например, разрыв циклического импорта в рантайме) — и тогда с комментарием «почему».
- snake_case / PascalCase / UPPER_CASE по общепринятым правилам.
- Никаких `# type: ignore` без причины; нет мёртвого/закомментированного кода; нет `print`, нет TODO без номера задачи.
- **Комментарии и docstring — только осмысленные.** Не заваливать файл шапкой и простынями docstring на каждый метод. Комментарий нужен, чтобы объяснить **«почему»** (не «что» — это и так видно из кода), неочевидное поведение, бизнес-правило, обходной путь. Одна строка docstring — если имя класса/функции неочевидно, иначе не пишем. Лучше один ёмкий, при необходимости чуть более длинный комментарий «почему», чем десять строк очевидного «что». Не дублировать комментарием то, что уже сказано именем переменной/метода. Язык комментариев — единообразно по проекту.
- Перед сдачей: `make lint` && `make mypy` && `uv run pytest`.

## 6. Конфигурация и логирование

- Все настройки — `src/core/config.py` (pydantic-settings); новые переменные — сразу в `.env.example`.
- `.env` — в `.gitignore`; секреты не попадают в git (проверять `git log`).
- Логи — JSON через `src/core/logging.py`, контекстные поля через contextvars.

## 7. Тестирование (`backend/tests/`)

- Unit — вся бизнес-логика (services, fifo, analytics); внешние API — моки (`unittest.mock`).
- Integration — PostgreSQL на localhost:5432, фикстуры с откатом транзакции и очисткой таблиц.
- Тесты (24 штуки):
  - `test_fifo.py` (8): single lot, multiple lots, exact stock, zero qty (ValidationError), partial last lot, insufficient stock, inventory after sales, recalculate_fifo_for_product.
  - `test_purchases.py` (3): create purchase, duplicate external_id (409), product not found (404).
  - `test_sales.py` (4): create sale + FIFO-списание, duplicate external_id (409), insufficient stock (400), product not found (404).
  - `test_analytics.py` (10): get_summary, get_product_analytics, get_marketplace_analytics, get_inventory, get_detail — каждый с и без фильтров по датам (from/to).
- Фикстуры в `tests/conftest.py`:
  - `async_session` — сессия БД с `engine.dispose()` перед каждым тестом.
  - `uow` — UnitOfWork поверх тестовой сессии с очисткой таблиц до/после теста.
  - `test_product`, `test_purchase`, `test_sale` — тестовые данные.
- Покрытие > 70%. Тест пишется под правило, которое легко сломать.

## 8. Чек-лист перед завершением задачи

- [ ] Слои соблюдены (routers → services → repositories), дубли устранены.
- [ ] Схемы Pydantic на входе/выходе, `response_model` указан.
- [ ] `make lint` && `make mypy` && `uv run pytest` — зелёные.
- [ ] Новые env-переменные — в `.env.example`; секретов в коде нет.
- [ ] Миграция (если менялись модели) применяется и откатывается.
- [ ] Логи вместо print, ошибки — через кастомные исключения.
- [ ] `[x]` в плане — только после подтверждения пользователя.
- [ ] Git: ветка от `develop`, коммит — только с разрешения, MR — создаёт пользователь.
