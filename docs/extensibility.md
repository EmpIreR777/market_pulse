# docs/extensibility.md

# Расширяемость market_pulse (EXPIM)

Система построена на трёхслойной архитектуре (`routers → services → repositories`), что позволяет подключать новые модули без переработки основы.

## 1. Как подключить новый модуль

Для новой бизнес-сущности достаточно добавить слои по одинаковому шаблону:

| Слой | Файл | Ответственность |
|------|------|-----------------|
| Модель | `backend/src/models/<entity>.py` | SQLAlchemy 2 модель + таблица |
| Миграция | `alembic/versions/<rev>.py` | Alembic-миграция (autogenerate + проверка) |
| Схема | `backend/src/schemas/<entity>.py` | Pydantic 2 схемы (Create / Response) |
| Репозиторий | `backend/src/repositories/<entity>s.py` | async-доступ к БД (`select()` SQLAlchemy 2) |
| Сервис | `backend/src/services/<entity>.py` | бизнес-сценарии, не знает про HTTP |
| Роутер | `backend/src/routers/v1/<entity>.py` | HTTP-эндпоинты через `Depends(get_*_service)` |
| Регистрация | `backend/src/routers/v1/__init__.py` | `include_router` с префиксом `/api/v1` |

Правила (см. `backend/AGENT.md`):
- Один сервис = один модуль; методы ≤ 30 строк, один уровень абстракции.
- Абстракции (ABC) только при ≥ 2 реализациях.
- Репозитории — без доменных правил; сервисы — без HTTP и без импорта `routers`.
- Ответы всегда через `response_model`.

## 2. Пример добавления новой сущности (например, `suppliers`)

1. Создать модель `backend/src/models/supplier.py`:
   ```python
   class Supplier(CreatedMixin, Base):
       __tablename__ = 'suppliers'
       name: Mapped[str] = mapped_column(String(255), nullable=False)
   ```
2. Сгенерировать и проверить миграцию: `make alembic-rev m="add_suppliers"`, `make alembic-up`.
3. Добавить схему `SupplierCreate`, `SupplierResponse` в `schemas/supplier.py`.
4. Добавить репозиторий `repositories/suppliers.py` с CRUD.
5. Добавить сервис `services/suppliers.py` со сценариями.
6. Добавить роутер `routers/v1/suppliers.py` с эндпоинтами и зарегистрировать в `routers/v1/__init__.py`.

Никаких изменений в существующих слоях не требуется — только новые файлы + регистрация роутера.

## 3. Как добавить новый маркетплейс

1. Добавить значение маркетплейса в колонку `marketplace` (`VARCHAR(32)`) — отдельная строка в существующих таблицах (`sales.marketplace`, `expenses.marketplace`, `marketplace_skus.markplace`). Нет необходимости в новых таблицах.
2. Добавить ограничение/список допустимых маркетплейсов в валидации (Pydantic-схема или сервис) при необходимости.
3. Реализовать клиент API нового маркетплейса (см. `docs/integrations.md`): аутентификация, ретраи, rate-limit, трансформация полей к общему контракту (`external_id`, `external_sku`, даты, qty, суммы).
4. Добавить upsert с идемпотентностью по `external_id` (ограничение `UNIQUE` уже есть на `purchases`, `sales`, `returns`, `expenses`).
5. Добавить мониторинг полноты (сверка по `external_id`, контрольные суммы) для нового маркетплейса.

Отчёты (`reporting_query.sql`) и FIFO-логика работают с новым маркетплейсом автоматически — они не жёстко завязаны на Ozon/WB, а оперируют полем `marketplace` и общими таблицами.

## 4. Границы

- Авторизация (auth/JWT) и фоновая обработка (Celery/RabbitMQ/Redis) не входят в текущий стек и потребуют отдельного решения при добавлении.
- Новые таблицы требуют Alembic-миграции в той же задаче.
