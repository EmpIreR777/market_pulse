# docs/epic-2-db.md

## Эпик 2 — БД

**Ветка:** `feature/epic-2-db` (от `develop`)

**Ссылка на PR:** —

### Задачи

- [ ] 1. DDL через SQLAlchemy 2 модели + Alembic миграция `001_init`:
  - `products(id, name, created_at)`
  - `marketplace_skus(id, product_id, marketplace, external_sku, unique(marketplace, external_sku))`
  - `purchases(id, product_id, purchase_date, qty, price, external_id unique, created_at, updated_at)`
  - `sales(id, product_id, marketplace, sale_date, qty, unit_price, external_id unique, created_at, updated_at)`
  - `returns(id, sale_id, return_date, qty, reason, external_id unique, created_at)`
  - `expenses(id, sale_id, marketplace, product_id, commission, logistics, advertising, external_id unique, created_at)`
  - `inventory_lots(id, purchase_id, product_id, qty_initial, qty_remaining, unit_price, purchase_date)`
  - `sale_lot_consumptions(id, sale_id, lot_id, qty, unit_price, cost)`
- [ ] 2. Индексы: `purchases(product_id, purchase_date)`, `sales(product_id, sale_date)`, `sales(marketplace, sale_date)`, `expenses(sale_id)`.
- [ ] 3. `seed.sql` — данные из ТЗ (применяется скриптом `apply_seed.py`, не через Alembic).
- [ ] 4. `updated_at` + `external_id unique` — задел под ретро-изменения и идемпотентность.

### Критерии

- [ ] БД поднимается с сидами

### Ссылка на PR/ветку

—
