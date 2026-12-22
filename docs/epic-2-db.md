# docs/epic-2-db.md

## Эпик 2 — БД

**Ветка:** `feature/epic-2-db` (от `develop`)

**Ссылка на PR:** —

### Задачи

- [x] 1. DDL через SQLAlchemy 2 модели + Alembic миграция `001_init`:
  - [x] `products(id, name, created_at)`
  - [x] `marketplace_skus(id, product_id, marketplace, external_sku, unique(marketplace, external_sku))`
  - [x] `purchases(id, product_id, purchase_date, qty, price, external_id unique, created_at, updated_at)`
  - [x] `sales(id, product_id, marketplace, sale_date, qty, unit_price, external_id unique, created_at, updated_at)`
  - [x] `returns(id, sale_id, return_date, qty, reason, external_id unique, created_at)`
  - [x] `expenses(id, sale_id, marketplace, product_id, commission, logistics, advertising, external_id unique, created_at)`
  - [x] `inventory_lots(id, purchase_id, product_id, qty_initial, qty_remaining, unit_price, purchase_date)`
  - [x] `sale_lot_consumptions(id, sale_id, lot_id, qty, unit_price, cost)`
- [x] 2. Индексы: `purchases(product_id, purchase_date)`, `sales(product_id, sale_date)`, `sales(marketplace, sale_date)`, `expenses(sale_id)`.
- [ ] 3. `seed.sql` — данные из ТЗ (применяется скриптом `apply_seed.py` вручную после миграции, не через Alembic).
- [x] 4. `updated_at` + `external_id unique` — задел под ретро-изменения и идемпотентность.

### Критерии

- [x] БД поднимается с таблицами (миграция применена через `alembic upgrade head`)

### Проверено

- `alembic revision --autogenerate` → создана `001_init.py`
- `alembic upgrade head` → применена к БД
- Все таблицы созданы: products, marketplace_skus, purchases, sales, returns, expenses, inventory_lots, sale_lot_consumptions, users
- Внешние ключи и уникальные ограничения на месте

### Ссылка на PR/ветку

—
