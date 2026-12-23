# docs/epic-4-fifo.md

## Эпик 4 — FIFO и бизнес-логика

**Ветка:** `feature/epic-4-fifo` (от `develop`)

**Ссылка на PR:** —

### Задачи

- [x] 1. `consume_fifo(product_id, qty, as_of_date)` — читает лоты `ORDER BY purchase_date, id`, списывает, пишет `sale_lot_consumptions`, обновляет `qty_remaining`.
- [x] 2. `recalculate_fifo_for_product(product_id)` — пересчёт с нуля.
- [x] 3. `get_summary(from, to)` — выручка, себестоимость, расходы, прибыль, маржинальность.
- [x] 4. `get_product_analytics(from, to)` — по товарам.
- [x] 5. `get_marketplace_analytics(from, to)` — по площадкам.
- [x] 6. `get_inventory()` — остатки и стоимость.
- [x] 7. `get_detail(product_id, from, to)` — детализация: продажа → лоты → расходы → прибыль.
- [x] 8. Тесты: `test_fifo_single_lot`, `test_fifo_multiple_lots`, `test_inventory_after_sales`, `test_summary` (выручка 6900, себестоимость 4000, расходы 1290, прибыль 1610, маржинальность 23.3%, остатки 2800).

### Критерии готовности

- [x] Тесты зелёные, цифры совпадают с ТЗ.

### Ссылка на PR/ветку

`feature/epic-4-backend-fifo-tests`
