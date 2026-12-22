# AGENT.md — Backend (Meeting Analyzer / here_listen)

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

Python 3.14 · FastAPI · SQLAlchemy 2 (async) · Alembic · Pydantic 2 · pydantic-settings · uv · pytest / pytest-asyncio / pytest-cov · ruff · mypy (strict) · Celery · RabbitMQ · Redis · PostgreSQL · passlib[bcrypt] · Sentry.

Управление: `make run`, `make lint`, `make mypy`, `make alembic-rev m="..."`, `make alembic-up`, `uv run pytest`.

## 2. Архитектура — три слоя

```
src/routers (HTTP/WS) → src/services (бизнес-логика) → src/repositories (БД)
                                             ↘ src/integrations (внешний мир)
```

- **routers** — валидация Pydantic, вызов сервиса, HTTP-ответ. Никакой бизнес-логики, никакого прямого SQL.
- **services** — сценарии и правила домена; не знают про HTTP; не импортируют `routers`.
- **repositories** — async-доступ к БД; без доменных правил («менеджер видит только свои» — в сервисе).
- **integrations** — внешние API (Whisper, LLM, Sheets, Telegram, PDF, storage); не импортируют `repositories`.
- **tasks** (Celery) — вызывают `services`, не наоборот.
- **core** — config, security, logging, exceptions, metrics, redis_client. Не содержит бизнес-логики.
- Абстракции (ABC) — только при ≥ 2 реализациях: `LLMProvider`, `TranscriptionProvider`, `FileStorage`. Одиночные — обычные классы.

## 3. Паттерны FastAPI

### Роутер
```python
# src/routers/meetings.py
from fastapi import APIRouter, Depends

router = APIRouter(prefix='/api/v1/meetings', tags=['meetings'])

@router.post('/upload', response_model=UploadResponse)
async def upload_meeting(
    file: UploadFile,
    user: User = Depends(get_current_user),       # зависимости — в deps.py
    service: MeetingService = Depends(get_meeting_service),
) -> UploadResponse:
    return await service.upload_meeting(file=file, manager_id=user.id)
```
- Регистрация — `include_router` в `src/app.py`; зависимости (`get_current_user`, `require_admin`, `get_*_service`) — в `src/routers/deps.py`.
- Ответы — всегда `response_model` (никаких `dict` из эндпоинтов).
- Префикс API — `/api/v1`; теги — по домену.

### Схемы Pydantic (`src/schemas/`)
- Отдельный модуль на домен: `auth.py`, `meeting.py`, `analysis.py`, `analytics.py`.
- Именование: `LoginRequest`, `TokenPair`, `MeetingResponse`, `MeetingListResponse`.
- Вход — строгая валидация (`EmailStr`, `UUID4`, `HttpUrl`); выход — `response_model`.

### Сервисы (`src/services/`)
- Один сервис = один модуль `<name>_service.py`; методы < ~30 строк, один уровень абстракции.
- Ошибки — кастомные исключения из `src/core/exceptions.py`; глобальный handler в `app.py` переводит их в HTTP-коды (400/401/403/404/409). Не пробрасывать сырые исключения наружу.
- Никаких `print` — только `logging` (JSON, с контекстом meeting_id/task_id).

### Репозитории (`src/repositories/`)
- Async-методы, `select()` в стиле SQLAlchemy 2.0, типизированные возвращаемые значения.
- Пагинация — единый контракт `{items, total, page, page_size}`.
- `IntegrityError` → rollback → повторный поиск (паттерн для дублей, Эпик 13).

### Аутентификация
- JWT в `src/core/security.py` (bcrypt cost 12, access 60 мин / refresh 30 дней).
- `get_current_user` проверяет тип токена `access`; для WS — `get_current_user_ws` (query-параметр).
- Роли: `admin` / `manager`; `require_admin` → 403.

## 4. Модели и миграции (SQLAlchemy 2 + Alembic)

- Модели — `src/models/`, декларативный `Base` + миксины (id UUID, created_at, updated_at).
- Стиль 2.0: `Mapped[...]` / `mapped_column(...)`, никаких устаревших `Column(...)` без нужды.
- Связи — явно, `relationship()` с `lazy` по умолчанию; JSONB — для checklist/segments.
- Индексы — частью модели (`index=True`, `unique=True`); изменения моделей **всегда** с миграцией в той же задаче.
- Миграции: autogenerate + **ручная проверка** сгенерированного; downgrade — где возможно. `make alembic-rev m="..."`, `make alembic-up`.

## 5. Celery (`src/tasks/`)

- Конфиг — `celery_app.py` (broker RabbitMQ, backend Redis, JSON, `task_acks_late`, `task_reject_on_worker_lost`, prefetch=1).
- Идемпотентность задач: проверка статуса (не PENDING → выход) + Redis-лок `lock:meeting:{id}` + `task_id=f"meeting:{meeting_id}"`.
- Прогресс — `publish_event(meeting_id, {...})` в Redis-канал `meeting:{id}`; событие = `{stage, progress, message}` / `{stage, error}`.
- try/except по каждому этапу: `error_message` в Meeting + событие `failed`; retry с backoff только для временных ошибок (429/5xx/таймаут); постоянные — DLQ.
- Задачи beat (дайджест, очистка) — отдельные модули, расписание в `celery_app.conf.beat_schedule`.

## 6. Интеграции (`src/integrations/`)

- Каждый внешний сервис — свой модуль + (если ≥ 2 реализаций) абстракция в `base.py`.
- Таймауты и ретраи обязательны: LLM — 60 с, backoff на 429/5xx; 4xx без ретрая.
- Оркестратор LLM: последовательность GigaChat → Claude → DeepSeek, лог каждого fallback, метрики.
- Секреты — только из `settings` (env); никогда в коде и логах.

## 7. Стиль кода (ruff + mypy strict)

- Кавычки **одинарные**, строка ≤ 120, полная типизация (аннотации везде, кроме тестов).
- Импорты: `known-first-party = ["src"]`, порядок — ruff isort.
- **Не добавлять `from __future__ import annotations` без нужды.** Проект на Python ≥ 3.14 — `X | Y` (PEP 604) и forward-references работают нативно (аннотации ленивые, PEP 649). Импорт допустим только при реальной необходимости (например, разрыв циклического импорта в рантайме) — и тогда с комментарием «почему».
- snake_case / PascalCase / UPPER_CASE по общепринятым правилам.
- Никаких `# type: ignore` без причины; нет мёртвого/закомментированного кода; нет `print`, нет TODO без номера задачи.
- **Комментарии и docstring — только осмысленные.** Не заваливать файл шапкой и простынями docstring на каждый метод. Комментарий нужен, чтобы объяснить **«почему»** (не «что» — это и так видно из кода), неочевидное поведение, бизнес-правило, обходной путь. Одна строка docstring — если имя класса/функции неочевидно, иначе не пишем. Лучше один ёмкий, при необходимости чуть более длинный комментарий «почему», чем десять строк очевидного «что». Не дублировать комментарием то, что уже сказано именем переменной/метода. Язык комментариев — единообразно по проекту.
- Перед сдачей: `make lint` && `make mypy` && `uv run pytest`.

## 8. Конфигурация и логирование

- Все настройки — `src/core/config.py` (pydantic-settings); новые переменные — сразу в `.env.example`.
- `.env` — в `.gitignore`; секреты не попадают в git (проверять `git log`).
- Логи — JSON через `src/core/logging.py`, контекстные поля (meeting_id, task_id) через contextvars.
- Sentry: инициализация в `app.py` и `celery_app.py`, `traces_sample_rate=0.1`, контекст — user_id/meeting_id/task_id.

## 9. Тестирование (`backend/tests/`)

- Unit — вся бизнес-логика (services, security, hashing, orchestrator, build_row); внешние API — моки (`respx`, `unittest.mock`).
- Integration — PostgreSQL в Docker, фикстуры с откатом транзакции, httpx AsyncClient.
- Покрытие > 70%. Тест не пишется «на будущее» — пишется под правило, которое легко сломать.

## 10. Чек-лист перед завершением задачи

- [ ] Слои соблюдены (routers → services → repositories/integrations), дубли устранены.
- [ ] Схемы Pydantic на входе/выходе, `response_model` указан.
- [ ] `make lint` && `make mypy` && `uv run pytest` — зелёные.
- [ ] Новые env-переменные — в `.env.example`; секретов в коде нет.
- [ ] Миграция (если менялись модели) применяется и откатывается.
- [ ] Логи вместо print, ошибки — через кастомные исключения.
- [ ] `[x]` в плане — только после подтверждения пользователя.
- [ ] Git: ветка от `develop`, коммит — только с разрешения, MR — создаёт пользователь.

