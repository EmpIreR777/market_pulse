# docs/db_schema.md

# Схема базы данных market_pulse (EXPIM)

Все таблицы созданы через SQLAlchemy 2.0 модели и применяются Alembic-миграцией `01c62b32d1fc_initial_schema` (ревизия `001_init`). Типы: `UUID` с `gen_random_uuid()` в качестве первичного ключа, `timestamptz` для дат, `Integer` для количеств и сумм (хранятся в минорных единицах валюты, например копейках).

## 1. DDL всех таблиц

```sql
-- extensions
CREATE EXTENSION IF NOT EXISTS pgcrypto;

-- products — каталог товаров
CREATE TABLE products (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- marketplace_skus — связь товара с внешним SKU маркетплейса (Ozon / WB)
CREATE TABLE marketplace_skus (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    product_id UUID NOT NULL REFERENCES products(id) ON DELETE CASCADE,
    marketplace VARCHAR(32) NOT NULL,
    external_sku VARCHAR(128) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    CONSTRAINT uq_marketplace_skus_marketplace_external_sku UNIQUE (marketplace, external_sku)
);

-- purchases — поступление товара (закупка)
CREATE TABLE purchases (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    product_id UUID NOT NULL REFERENCES products(id) ON DELETE CASCADE,
    purchase_date TIMESTAMPTZ NOT NULL,
    qty INTEGER NOT NULL,
    price INTEGER NOT NULL,
    external_id VARCHAR(128) NOT NULL UNIQUE,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- sales — продажа товара
CREATE TABLE sales (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    product_id UUID NOT NULL REFERENCES products(id) ON DELETE CASCADE,
    marketplace VARCHAR(32) NOT NULL,
    sale_date TIMESTAMPTZ NOT NULL,
    qty INTEGER NOT NULL,
    unit_price INTEGER NOT NULL,
    external_id VARCHAR(128) NOT NULL UNIQUE,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- returns — возвраты по продаже
CREATE TABLE returns (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    sale_id UUID NOT NULL REFERENCES sales(id) ON DELETE CASCADE,
    return_date TIMESTAMPTZ NOT NULL,
    qty INTEGER NOT NULL,
    reason VARCHAR(255) NOT NULL,
    external_id VARCHAR(128) NOT NULL UNIQUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- expenses — расходы по продаже (комиссия, логистика, реклама)
CREATE TABLE expenses (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    sale_id UUID NOT NULL REFERENCES sales(id) ON DELETE CASCADE,
    marketplace VARCHAR(32) NOT NULL,
    product_id UUID NOT NULL REFERENCES products(id) ON DELETE CASCADE,
    commission INTEGER NOT NULL,
    logistics INTEGER NOT NULL,
    advertising INTEGER NOT NULL,
    external_id VARCHAR(128) NOT NULL UNIQUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- inventory_lots — лоты остатков по закупочной цене (FIFO)
CREATE TABLE inventory_lots (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    purchase_id UUID NOT NULL REFERENCES purchases(id) ON DELETE CASCADE,
    product_id UUID NOT NULL REFERENCES products(id) ON DELETE CASCADE,
    qty_initial INTEGER NOT NULL,
    qty_remaining INTEGER NOT NULL,
    unit_price INTEGER NOT NULL,
    purchase_date TIMESTAMPTZ NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- sale_lot_consumptions — FIFO-списание лота при продаже
CREATE TABLE sale_lot_consumptions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    sale_id UUID NOT NULL REFERENCES sales(id) ON DELETE CASCADE,
    lot_id UUID NOT NULL REFERENCES inventory_lots(id) ON DELETE CASCADE,
    qty INTEGER NOT NULL,
    unit_price INTEGER NOT NULL,
    cost INTEGER NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
```

## 2. Индексы

| Таблица | Индекс | Колонки | Назначение |
|---------|--------|---------|------------|
| purchases | `ix_purchases_product_id_purchase_date` | `product_id`, `purchase_date` | Быстрая выборка поступлений товара за период |
| sales | `ix_sales_product_id_sale_date` | `product_id`, `sale_date` | Агрегация продаж по товару и дате (отчётность) |
| sales | `ix_sales_marketplace_sale_date` | `marketplace`, `sale_date` | Агрегация продаж по маркетплейсу и дате |
| expenses | `ix_expenses_sale_id` | `sale_id` | Поиск расходов по продаже |

Все индексы неуникальные (не уникальные), созданы через `op.create_index`.

## 3. Уникальные ограничения и внешние ключи

| Ограничение | Таблица | Колонки | Назначение |
|-------------|---------|---------|------------|
| `uq_marketplace_skus_marketplace_external_sku` | marketplace_skus | (marketplace, external_sku) | Один SKU на маркетплейс |
| `external_id UNIQUE` | purchases | external_id | Идемпотентность закупок |
| `external_id UNIQUE` | sales | external_id | Идемпотентность продаж |
| `external_id UNIQUE` | returns | external_id | Идемпотентность возвратов |
| `external_id UNIQUE` | expenses | external_id | Идемпотентность расходов |
| FK `products(id) ON DELETE CASCADE` | marketplace_skus, purchases, sales, expenses, inventory_lots | product_id | Каскадное удаление при удалении товара |
| FK `sales(id) ON DELETE CASCADE` | returns, expenses, sale_lot_consumptions | sale_id | Каскадное удаление при удалении продажи |
| FK `purchases(id) ON DELETE CASCADE` | inventory_lots | purchase_id | Каскадное удаление при удалении закупки |
| FK `inventory_lots(id) ON DELETE CASCADE` | sale_lot_consumptions | lot_id | Каскадное удаление при удалении лота |

`updated_at` на `purchases` и `sales` — задел под отслеживание изменений за предыдущий период (см. `docs/integrations.md`).

## 4. ER-диаграмма

```mermaid
erDiagram
    products ||--o{ marketplace_skus : "содержит"
    products ||--o{ purchases : "закупается"
    products ||--o{ sales : "продается"
    products ||--o{ expenses : "имеет расходы"
    products ||--o{ inventory_lots : "остатки в лотах"

    purchases ||--|{ inventory_lots : "формирует лоты"

    sales ||--o{ returns : "имеет возвраты"
    sales ||--o{ expenses : "имеет расходы"
    sales ||--o{ sale_lot_consumptions : "FIFO-списание"

    inventory_lots ||--o{ sale_lot_consumptions : "списовывается"
```

## 5. Соответствие SQLAlchemy-моделям

DDL выше полностью соответствует моделям в `backend/src/models/`:
- `Product` → `products`
- `MarketplaceSku` → `marketplace_skus`
- `Purchase` → `purchases`
- `Sale` → `sales`
- `Return` → `returns`
- `Expense` → `expenses`
- `InventoryLot` → `inventory_lots`
- `SaleLotConsumption` → `sale_lot_consumptions`

Все `ForeignKey`, `unique=True`, `UniqueConstraint`, `Index` и миксины (`CreatedMixin`, `TimestampMixin`) отражены в DDL.
