# docs/epic-3-backend-structure.md

## Эпик 3 — Бекенд: структура проекта

**Ветка:** `feature/epic-3-backend-structure` (от `develop`)

**Ссылка на PR:** —

### Структура

```
backend/src/
├── app.py
├── core/db.py
├── models/
│   ├── base.py
│   ├── user.py
│   ├── product.py
│   ├── marketplace_sku.py
│   ├── purchase.py
│   ├── sale.py
│   ├── return_.py
│   ├── expense.py
│   ├── inventory_lot.py
│   └── sale_lot_consumption.py
├── schemas/
│   ├── __init__.py
│   ├── analytics.py
│   ├── expense.py
│   ├── inventory_lot.py
│   ├── product.py
│   ├── purchase.py
│   ├── sale.py
│   └── sale_lot_consumption.py
├── repositories/
│   ├── base.py
│   ├── products.py
│   ├── purchases.py
│   ├── sales.py
│   ├── expenses.py
│   ├── inventory_lots.py
│   └── sale_lot_consumptions.py
├── uow.py
├── services/
│   ├── fifo.py
│   ├── purchases.py
│   ├── sales.py
│   └── analytics.py
├── routers/
│   ├── __init__.py
│   ├── deps.py
│   ├── health.py
│   └── v1/
│       ├── __init__.py
│       ├── analytics.py
│       ├── expenses.py
│       ├── purchases.py
│       └── sales.py
```

### Задачи

- [x] 1. `repositories/base.py` — базовый репозиторий с CRUD.
- [x] 2. `repositories/*.py` — репозитории по сущностям.
- [x] 3. `uow.py` — Unit of Work.
- [x] 4. `services/fifo.py` — `consume_fifo`, `recalculate_fifo_for_product`.
- [x] 5. `services/purchases.py` — добавление поступления.
- [x] 6. `services/sales.py` — добавление продажи.
- [x] 7. `services/analytics.py` — 5 методов аналитики.
- [x] 8. `schemas/` — Pydantic-схемы для всех эндпоинтов (файлы по сущностям).
- [x] 9. `routers/v1/*.py` — эндпоинты v1, вызывают сервисы через UoW.

### Критерии готовности

- [x] Слои соблюдены (routers → services → repositories), дубли устранены.
- [x] Схемы Pydantic на входе/выходе, `response_model` указан.
- [x] `make lint` && `make mypy` && `uv run pytest` — зелёные.

### Ссылка на PR/ветку

`feature/epic-4-backend-fifo-tests` (эпик 3+4 выполнены вместе на этой ветке)
