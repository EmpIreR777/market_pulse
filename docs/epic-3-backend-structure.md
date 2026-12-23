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

- [ ] 1. `repositories/base.py` — базовый репозиторий с CRUD.
- [ ] 2. `repositories/*.py` — репозитории по сущностям.
- [ ] 3. `uow.py` — Unit of Work.
- [ ] 4. `services/fifo.py` — `consume_fifo`, `recalculate_fifo_for_product`.
- [ ] 5. `services/purchases.py` — добавление поступления.
- [ ] 6. `services/sales.py` — добавление продажи.
- [ ] 7. `services/analytics.py` — 5 методов аналитики.
- [ ] 8. `schemas/` — Pydantic-схемы для всех эндпоинтов (файлы по сущностям).
- [ ] 9. `routers/v1/*.py` — эндпоинты v1, вызывают сервисы через UoW.

### Критерии готовности

- [ ] Слои соблюдены (routers → services → repositories), дубли устранены.
- [ ] Схемы Pydantic на входе/выходе, `response_model` указан.
- [ ] `make lint` && `make mypy` && `uv run pytest` — зелёные.

### Ссылка на PR/ветку

—
