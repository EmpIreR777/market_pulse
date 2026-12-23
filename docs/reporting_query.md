# docs/reporting_query.md

# Отчётный SQL-запрос (reporting_query.sql)

Файл запроса расположен в корне проекта: `reporting_query.sql`.

## 1. Проверка файла

Файл `reporting_query.sql` существует, содержит один SQL-запрос без параметров вне CTE, корректно открывается и не содержит синтаксических ошибок PostgreSQL. Запрос используетиманые параметры `:from_date` и `:to_date`.

## 2. Параметры

| Параметр | Тип | Обязательный | Описание |
|----------|-----|--------------|----------|
| `:from_date` | `TIMESTAMPTZ` | Нет | Начало периода (включительно), фильтр по `sales.sale_date`. Если `NULL` — фильтр не применяется. |
| `:to_date` | `TIMESTAMPTZ` | Нет | Конец периода (включительно), фильтр по `sales.sale_date`. Если `NULL` — фильтр не применяется. |

Применение в запросе:
```sql
WHERE (:from_date IS NULL OR s.sale_date >= :from_date)
  AND (:to_date IS NULL OR s.sale_date <= :to_date)
```

## 3. Какие метрики считает запрос

Запрос возвращает сводный отчёт по всем товарам (`products`), по одному ряду на товар:

| Метрика | Колонка | Способ расчёта |
|---------|---------|----------------|
| ID товара | `product_id` | `p.id` |
| Название товара | `product_name` | `p.name` |
| Выручка | `revenue` | `SUM(qty * unit_price)` по продажам в период |
| Себестоимость (FIFO) | `cost` | `SUM(cost)` из `sale_lot_consumptions` |
| Расходы | `expenses` | `SUM(commission + logistics + advertising)` из `expenses` |
| Прибыль | `profit` | `revenue - cost - expenses` |
| Маржинальность, % | `margin` | `ROUND(profit / revenue * 100, 2)` (0 при выручке = 0) |
| Остаток, шт. | `qty_remaining` | `SUM(qty_remaining)` из `inventory_lots` |
| Стоимость остатков | `inventory_cost` | `SUM(qty_remaining * unit_price)` из `inventory_lots` |
| Чистая позиция | `net_position` | `profit - inventory_cost` |

### Особенности реализации

- Продажи и остатки агрегируются отдельными CTE (`product_sales`, `product_inventory`) перед джойном с `products`, чтобы избежать картезианского произведения (fan-out / дублирование строк при множественных лотах и расходах на одну продажу).
- Фильтр по дате применяется только к `sales.sale_date` (CTE `sales_in_period`); остаточная стоимость считается по текущему состоянию `inventory_lots` без датового фильтра.
- `COALESCE(..., 0)` используется везде, чтобы отсутствующие продажи/остатки не давали `NULL`.
- Результат сортируется по `profit DESC NULLS LAST`.

## 4. Пример вызова

```sql
-- Отчёт за январь 2026
\set from_date '2026-01-01 00:00:00+00'
\set to_date '2026-01-31 23:59:59+00'
\i reporting_query.sql
```

Или через параметризованный клиент (например, `psycopg2` / SQLAlchemy), передав `:from_date` и `:to_date`.
