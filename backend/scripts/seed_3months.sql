-- seed_3months.sql — тестовые данные EXPIM за 3 месяца (октябрь-декабрь 2026)
-- ООО «Экспим-Консалт» — ароматы для дома и автомобиля
-- Все UUID генерируются через gen_random_uuid(), связи через JOIN по имени товара / external_id.
-- Применяется скриптом backend/scripts/apply_seed_3months.py (idempotent, ON CONFLICT).
-- Не применяется через Alembic.

-- ============================================================
-- 1. ТОВАРЫ (products)
-- ============================================================
TRUNCATE TABLE sale_lot_consumptions, returns, expenses, sales, inventory_lots, purchases, marketplace_skus, products RESTART IDENTITY CASCADE;

INSERT INTO products (name, created_at) VALUES
    ('Диффузор для дома «Лавандовые поля»', NOW()),
    ('Диффузор для дома «Цитрусовое утро»', NOW()),
    ('Ароматизатор для авто «Новый салон»', NOW()),
    ('Ароматизатор для авто «Черный лес»', NOW()),
    ('Аромалампа керамическая «Уютный дом»', NOW()),
    ('Свеча ароматическая «Ванильный комфорт»', NOW())
ON CONFLICT (id) DO NOTHING;

-- ============================================================
-- 2. MARKETPLACE SKUs (связь по имени товара)
-- ============================================================
INSERT INTO marketplace_skus (product_id, marketplace, external_sku)
SELECT p.id, s.marketplace, s.external_sku
FROM products p
CROSS JOIN LATERAL (VALUES
    ('ozon', 'EXP-HOME-LAV-001'),
    ('wb',   'EXP-HOME-LAV-002')
) AS s(marketplace, external_sku)
WHERE p.name = 'Диффузор для дома «Лавандовые поля»'
ON CONFLICT (marketplace, external_sku) DO NOTHING;

INSERT INTO marketplace_skus (product_id, marketplace, external_sku)
SELECT p.id, s.marketplace, s.external_sku
FROM products p
CROSS JOIN LATERAL (VALUES
    ('ozon', 'EXP-HOME-CIT-001'),
    ('wb',   'EXP-HOME-CIT-002')
) AS s(marketplace, external_sku)
WHERE p.name = 'Диффузор для дома «Цитрусовое утро»'
ON CONFLICT (marketplace, external_sku) DO NOTHING;

INSERT INTO marketplace_skus (product_id, marketplace, external_sku)
SELECT p.id, s.marketplace, s.external_sku
FROM products p
CROSS JOIN LATERAL (VALUES
    ('ozon', 'EXP-CAR-NEW-001'),
    ('wb',   'EXP-CAR-NEW-002')
) AS s(marketplace, external_sku)
WHERE p.name = 'Ароматизатор для авто «Новый салон»'
ON CONFLICT (marketplace, external_sku) DO NOTHING;

INSERT INTO marketplace_skus (product_id, marketplace, external_sku)
SELECT p.id, s.marketplace, s.external_sku
FROM products p
CROSS JOIN LATERAL (VALUES
    ('ozon', 'EXP-CAR-BLK-001'),
    ('wb',   'EXP-CAR-BLK-002')
) AS s(marketplace, external_sku)
WHERE p.name = 'Ароматизатор для авто «Черный лес»'
ON CONFLICT (marketplace, external_sku) DO NOTHING;

INSERT INTO marketplace_skus (product_id, marketplace, external_sku)
SELECT p.id, s.marketplace, s.external_sku
FROM products p
CROSS JOIN LATERAL (VALUES
    ('ozon', 'EXP-LAMP-CER-001'),
    ('wb',   'EXP-LAMP-CER-002')
) AS s(marketplace, external_sku)
WHERE p.name = 'Аромалампа керамическая «Уютный дом»'
ON CONFLICT (marketplace, external_sku) DO NOTHING;

INSERT INTO marketplace_skus (product_id, marketplace, external_sku)
SELECT p.id, s.marketplace, s.external_sku
FROM products p
CROSS JOIN LATERAL (VALUES
    ('ozon', 'EXP-CANDLE-VAN-001'),
    ('wb',   'EXP-CANDLE-VAN-002')
) AS s(marketplace, external_sku)
WHERE p.name = 'Свеча ароматическая «Ванильный комфорт»'
ON CONFLICT (marketplace, external_sku) DO NOTHING;

-- ============================================================
-- 3. ПОСТУПЛЕНИЯ за 3 месяца (октябрь-декабрь 2026)
-- ============================================================
INSERT INTO purchases (product_id, purchase_date, qty, price, external_id, created_at, updated_at)
SELECT p.id, d.purchase_date::timestamptz, d.qty, d.price, d.external_id, NOW(), NOW()
FROM products p
CROSS JOIN LATERAL (VALUES
    -- Октябрь: Лавандовые поля
    ('Диффузор для дома «Лавандовые поля»', '2026-10-01', 120, 800, 'PUR-LAV-OCT-001'),
    ('Диффузор для дома «Лавандовые поля»', '2026-10-20', 100, 810, 'PUR-LAV-OCT-002'),
    -- Октябрь: Цитрусовое утро
    ('Диффузор для дома «Цитрусовое утро»', '2026-10-02', 100, 750, 'PUR-CIT-OCT-001'),
    ('Диффузор для дома «Цитрусовое утро»', '2026-10-22', 80, 760, 'PUR-CIT-OCT-002'),
    -- Октябрь: Новый салон
    ('Ароматизатор для авто «Новый салон»', '2026-10-03', 250, 340, 'PUR-CAR-NEW-OCT-001'),
    ('Ароматизатор для авто «Новый салон»', '2026-10-25', 200, 345, 'PUR-CAR-NEW-OCT-002'),
    -- Октябрь: Черный лес
    ('Ароматизатор для авто «Черный лес»', '2026-10-04', 180, 370, 'PUR-CAR-BLK-OCT-001'),
    ('Ароматизатор для авто «Черный лес»', '2026-10-26', 150, 375, 'PUR-CAR-BLK-OCT-002'),
    -- Октябрь: Аромалампа
    ('Аромалампа керамическая «Уютный дом»', '2026-10-05', 60, 1180, 'PUR-LAMP-OCT-001'),
    -- Октябрь: Свеча
    ('Свеча ароматическая «Ванильный комфорт»', '2026-10-06', 100, 440, 'PUR-CANDLE-OCT-001'),

    -- Ноябрь: Лавандовые поля
    ('Диффузор для дома «Лавандовые поля»', '2026-11-05', 110, 805, 'PUR-LAV-NOV-001'),
    ('Диффузор для дома «Лавандовые поля»', '2026-11-25', 90, 815, 'PUR-LAV-NOV-002'),
    -- Ноябрь: Цитрусовое утро
    ('Диффузор для дома «Цитрусовое утро»', '2026-11-08', 90, 755, 'PUR-CIT-NOV-001'),
    ('Диффузор для дома «Цитрусовое утро»', '2026-11-28', 70, 765, 'PUR-CIT-NOV-002'),
    -- Ноябрь: Новый салон
    ('Ароматизатор для авто «Новый салон»', '2026-11-03', 220, 342, 'PUR-CAR-NEW-NOV-001'),
    ('Ароматизатор для авто «Новый салон»', '2026-11-22', 180, 348, 'PUR-CAR-NEW-NOV-002'),
    -- Ноябрь: Черный лес
    ('Ароматизатор для авто «Черный лес»', '2026-11-07', 160, 372, 'PUR-CAR-BLK-NOV-001'),
    ('Ароматизатор для авто «Черный лес»', '2026-11-27', 130, 378, 'PUR-CAR-BLK-NOV-002'),
    -- Ноябрь: Аромалампа
    ('Аромалампа керамическая «Уютный дом»', '2026-11-10', 40, 1190, 'PUR-LAMP-NOV-001'),
    -- Ноябрь: Свеча
    ('Свеча ароматическая «Ванильный комфорт»', '2026-11-12', 70, 445, 'PUR-CANDLE-NOV-001'),

    -- Декабрь: Лавандовые поля
    ('Диффузор для дома «Лавандовые поля»', '2026-12-05', 100, 800, 'PUR-LAV-DEC-001'),
    ('Диффузор для дома «Лавандовые поля»', '2026-12-20', 80, 820, 'PUR-LAV-DEC-002'),
    -- Декабрь: Цитрусовое утро
    ('Диффузор для дома «Цитрусовое утро»', '2026-12-08', 80, 750, 'PUR-CIT-DEC-001'),
    ('Диффузор для дома «Цитрусовое утро»', '2026-12-22', 60, 770, 'PUR-CIT-DEC-002'),
    -- Декабрь: Новый салон
    ('Ароматизатор для авто «Новый салон»', '2026-12-03', 200, 350, 'PUR-CAR-NEW-DEC-001'),
    ('Ароматизатор для авто «Новый салон»', '2026-12-25', 160, 360, 'PUR-CAR-NEW-DEC-002'),
    -- Декабрь: Черный лес
    ('Ароматизатор для авто «Черный лес»', '2026-12-07', 140, 380, 'PUR-CAR-BLK-DEC-001'),
    ('Ароматизатор для авто «Черный лес»', '2026-12-22', 120, 390, 'PUR-CAR-BLK-DEC-002'),
    -- Декабрь: Аромалампа
    ('Аромалампа керамическая «Уютный дом»', '2026-12-10', 50, 1200, 'PUR-LAMP-DEC-001'),
    -- Декабрь: Свеча
    ('Свеча ароматическая «Ванильный комфорт»', '2026-12-12', 80, 450, 'PUR-CANDLE-DEC-001'),
    ('Свеча ароматическая «Ванильный комфорт»', '2026-12-28', 60, 470, 'PUR-CANDLE-DEC-002')
) AS d(product_name, purchase_date, qty, price, external_id)
WHERE p.name = d.product_name
ON CONFLICT (external_id) DO NOTHING;

-- ============================================================
-- 4. ИНВЕНТАРНЫЕ ЛОТЫ (по каждому поступлению)
-- ============================================================
INSERT INTO inventory_lots (purchase_id, product_id, qty_initial, qty_remaining, unit_price, purchase_date)
SELECT p.id, p.product_id, p.qty, p.qty, p.price, p.purchase_date
FROM purchases p
WHERE NOT EXISTS (SELECT 1 FROM inventory_lots il WHERE il.purchase_id = p.id);

-- ============================================================
-- 5. ПРОДАЖИ за 3 месяца (октябрь-декабрь 2026)
-- ============================================================
INSERT INTO sales (product_id, marketplace, sale_date, qty, unit_price, external_id, created_at, updated_at)
SELECT p.id, d.marketplace, d.sale_date::timestamptz, d.qty, d.unit_price, d.external_id, NOW(), NOW()
FROM products p
CROSS JOIN LATERAL (VALUES
    -- Октябрь: Лавандовые поля
    ('Диффузор для дома «Лавандовые поля»', 'ozon', '2026-10-05', 25, 1500, 'SAL-LAV-OZ-OCT-001'),
    ('Диффузор для дома «Лавандовые поля»', 'wb',   '2026-10-08', 20, 1500, 'SAL-LAV-WB-OCT-001'),
    ('Диффузор для дома «Лавандовые поля»', 'ozon', '2026-10-15', 30, 1600, 'SAL-LAV-OZ-OCT-002'),
    ('Диффузор для дома «Лавандовые поля»', 'wb',   '2026-10-22', 18, 1600, 'SAL-LAV-WB-OCT-002'),
    -- Октябрь: Цитрусовое утро
    ('Диффузор для дома «Цитрусовое утро»', 'ozon', '2026-10-06', 22, 1400, 'SAL-CIT-OZ-OCT-001'),
    ('Диффузор для дома «Цитрусовое утро»', 'wb',   '2026-10-10', 18, 1400, 'SAL-CIT-WB-OCT-001'),
    ('Диффузор для дома «Цитрусовое утро»', 'ozon', '2026-10-20', 20, 1450, 'SAL-CIT-OZ-OCT-002'),
    -- Октябрь: Новый салон
    ('Ароматизатор для авто «Новый салон»', 'ozon', '2026-10-07', 50, 650, 'SAL-CAR-NEW-OZ-OCT-001'),
    ('Ароматизатор для авто «Новый салон»', 'wb',   '2026-10-12', 40, 650, 'SAL-CAR-NEW-WB-OCT-001'),
    ('Ароматизатор для авто «Новый салон»', 'ozon', '2026-10-25', 45, 680, 'SAL-CAR-NEW-OZ-OCT-002'),
    -- Октябрь: Черный лес
    ('Ароматизатор для авто «Черный лес»', 'ozon', '2026-10-09', 35, 720, 'SAL-CAR-BLK-OZ-OCT-001'),
    ('Ароматизатор для авто «Черный лес»', 'wb',   '2026-10-14', 30, 720, 'SAL-CAR-BLK-WB-OCT-001'),
    -- Октябрь: Аромалампа
    ('Аромалампа керамическая «Уютный дом»', 'ozon', '2026-10-11', 5, 2200, 'SAL-LAMP-OZ-OCT-001'),
    ('Аромалампа керамическая «Уютный дом»', 'wb',   '2026-10-18', 4, 2200, 'SAL-LAMP-WB-OCT-001'),
    -- Октябрь: Свеча
    ('Свеча ароматическая «Ванильный комфорт»', 'ozon', '2026-10-13', 8, 850, 'SAL-CANDLE-OZ-OCT-001'),
    ('Свеча ароматическая «Ванильный комфорт»', 'wb',   '2026-10-19', 6, 850, 'SAL-CANDLE-WB-OCT-001'),

    -- Ноябрь: Лавандовые поля
    ('Диффузор для дома «Лавандовые поля»', 'ozon', '2026-11-05', 28, 1550, 'SAL-LAV-OZ-NOV-001'),
    ('Диффузор для дома «Лавандовые поля»', 'wb',   '2026-11-09', 22, 1550, 'SAL-LAV-WB-NOV-001'),
    ('Диффузор для дома «Лавандовые поля»', 'ozon', '2026-11-18', 32, 1650, 'SAL-LAV-OZ-NOV-002'),
    ('Диффузор для дома «Лавандовые поля»', 'wb',   '2026-11-25', 20, 1650, 'SAL-LAV-WB-NOV-002'),
    -- Ноябрь: Цитрусовое утро
    ('Диффузор для дома «Цитрусовое утро»', 'ozon', '2026-11-06', 20, 1450, 'SAL-CIT-OZ-NOV-001'),
    ('Диффузор для дома «Цитрусовое утро»', 'wb',   '2026-11-12', 15, 1450, 'SAL-CIT-WB-NOV-001'),
    ('Диффузор для дома «Цитрусовое утро»', 'ozon', '2026-11-22', 18, 1500, 'SAL-CIT-OZ-NOV-002'),
    -- Ноябрь: Новый салон
    ('Ароматизатор для авто «Новый салон»', 'ozon', '2026-11-04', 48, 660, 'SAL-CAR-NEW-OZ-NOV-001'),
    ('Ароматизатор для авто «Новый салон»', 'wb',   '2026-11-11', 42, 660, 'SAL-CAR-NEW-WB-NOV-001'),
    ('Ароматизатор для авто «Новый салон»', 'ozon', '2026-11-24', 44, 690, 'SAL-CAR-NEW-OZ-NOV-002'),
    -- Ноябрь: Черный лес
    ('Ароматизатор для авто «Черный лес»', 'ozon', '2026-11-08', 32, 730, 'SAL-CAR-BLK-OZ-NOV-001'),
    ('Ароматизатор для авто «Черный лес»', 'wb',   '2026-11-15', 28, 730, 'SAL-CAR-BLK-WB-NOV-001'),
    -- Ноябрь: Аромалампа
    ('Аромалампа керамическая «Уютный дом»', 'ozon', '2026-11-12', 4, 2250, 'SAL-LAMP-OZ-NOV-001'),
    ('Аромалампа керамическая «Уютный дом»', 'wb',   '2026-11-19', 3, 2250, 'SAL-LAMP-WB-NOV-001'),
    -- Ноябрь: Свеча
    ('Свеча ароматическая «Ванильный комфорт»', 'ozon', '2026-11-14', 7, 880, 'SAL-CANDLE-OZ-NOV-001'),
    ('Свеча ароматическая «Ванильный комфорт»', 'wb',   '2026-11-21', 5, 880, 'SAL-CANDLE-WB-NOV-001'),

    -- Декабрь: Лавандовые поля
    ('Диффузор для дома «Лавандовые поля»', 'ozon', '2026-12-05', 30, 1600, 'SAL-LAV-OZ-DEC-001'),
    ('Диффузор для дома «Лавандовые поля»', 'wb',   '2026-12-08', 25, 1600, 'SAL-LAV-WB-DEC-001'),
    ('Диффузор для дома «Лавандовые поля»', 'ozon', '2026-12-15', 30, 1700, 'SAL-LAV-OZ-DEC-002'),
    ('Диффузор для дома «Лавандовые поля»', 'wb',   '2026-12-22', 22, 1700, 'SAL-LAV-WB-DEC-002'),
    -- Декабрь: Цитрусовое утро
    ('Диффузор для дома «Цитрусовое утро»', 'ozon', '2026-12-06', 22, 1500, 'SAL-CIT-OZ-DEC-001'),
    ('Диффузор для дома «Цитрусовое утро»', 'wb',   '2026-12-10', 18, 1500, 'SAL-CIT-WB-DEC-001'),
    ('Диффузор для дома «Цитрусовое утро»', 'ozon', '2026-12-20', 20, 1550, 'SAL-CIT-OZ-DEC-002'),
    -- Декабрь: Новый салон
    ('Ароматизатор для авто «Новый салон»', 'ozon', '2026-12-03', 60, 690, 'SAL-CAR-NEW-OZ-DEC-001'),
    ('Ароматизатор для авто «Новый салон»', 'wb',   '2026-12-09', 50, 690, 'SAL-CAR-NEW-WB-DEC-001'),
    ('Ароматизатор для авто «Новый салон»', 'ozon', '2026-12-25', 40, 720, 'SAL-CAR-NEW-OZ-DEC-002'),
    -- Декабрь: Черный лес
    ('Ароматизатор для авто «Черный лес»', 'ozon', '2026-12-07', 40, 750, 'SAL-CAR-BLK-OZ-DEC-001'),
    ('Ароматизатор для авто «Черный лес»', 'wb',   '2026-12-14', 35, 750, 'SAL-CAR-BLK-WB-DEC-001'),
    -- Декабрь: Аромалампа
    ('Аромалампа керамическая «Уютный дом»', 'ozon', '2026-12-10', 5, 2300, 'SAL-LAMP-OZ-DEC-001'),
    ('Аромалампа керамическая «Уютный дом»', 'wb',   '2026-12-18', 4, 2300, 'SAL-LAMP-WB-DEC-001'),
    -- Декабрь: Свеча
    ('Свеча ароматическая «Ванильный комфорт»', 'ozon', '2026-12-12', 8, 900, 'SAL-CANDLE-OZ-DEC-001'),
    ('Свеча ароматическая «Ванильный комфорт»', 'wb',   '2026-12-22', 6, 900, 'SAL-CANDLE-WB-DEC-001')
) AS d(product_name, marketplace, sale_date, qty, unit_price, external_id)
WHERE p.name = d.product_name
ON CONFLICT (external_id) DO NOTHING;

-- ============================================================
-- 6. ВОЗВРАТЫ (returns) — часть продаж возвращена в течение месяца
-- ============================================================
INSERT INTO returns (sale_id, return_date, qty, reason, external_id, created_at)
SELECT s.id,
    s.sale_date + interval '5 days',
    CASE
        WHEN s.qty > 10 THEN round(s.qty * 0.1)::int
        WHEN s.qty > 5  THEN 2
        ELSE 1
    END,
    'Некачественный товар',
    'RET-' || substr(s.external_id, 5), NOW()
FROM sales s
WHERE s.qty > 5
  AND s.sale_date >= '2026-10-01'::timestamptz
  AND s.sale_date <= '2026-12-31'::timestamptz
  AND NOT EXISTS (SELECT 1 FROM returns r WHERE r.sale_id = s.id);

-- ============================================================
-- 7. РАСХОДЫ (expenses) по каждой продаже
-- ============================================================
INSERT INTO expenses (sale_id, marketplace, product_id, commission, logistics, advertising, external_id, created_at)
SELECT s.id, s.marketplace, s.product_id,
    round(s.qty * 15)::int,
    round(s.qty * 10)::int,
    round(s.qty * 5)::int,
    'EXP-' || substr(s.external_id, 5), NOW()
FROM sales s
WHERE NOT EXISTS (SELECT 1 FROM expenses e WHERE e.sale_id = s.id);

-- ============================================================
-- 8. FIFO СПИСАНИЯ (sale_lot_consumptions)
-- Для каждой продажи списываем по лотам в порядке purchase_date ASC.
-- ============================================================
DO $$
DECLARE
    v_sale_id uuid;
    v_product_id uuid;
    v_sale_qty int;
    v_remaining int;
    v_lot_id uuid;
    v_lot_remaining int;
    v_consume_qty int;
    v_lot_price int;
BEGIN
    FOR v_sale_id, v_product_id, v_sale_qty IN
        SELECT s.id, s.product_id, s.qty
        FROM sales s
        WHERE NOT EXISTS (SELECT 1 FROM sale_lot_consumptions slc WHERE slc.sale_id = s.id)
        ORDER BY s.sale_date, s.id
    LOOP
        v_remaining := v_sale_qty;

        FOR v_lot_id, v_lot_remaining, v_lot_price IN
            SELECT il.id, il.qty_remaining, il.unit_price
            FROM inventory_lots il
            WHERE il.product_id = v_product_id
              AND il.qty_remaining > 0
            ORDER BY il.purchase_date ASC, il.id ASC
            FOR UPDATE
        LOOP
            IF v_remaining <= 0 THEN
                EXIT;
            END IF;

            v_consume_qty := LEAST(v_remaining, v_lot_remaining);

            INSERT INTO sale_lot_consumptions (sale_id, lot_id, qty, unit_price, cost)
            VALUES (v_sale_id, v_lot_id, v_consume_qty, v_lot_price, v_consume_qty * v_lot_price);

            UPDATE inventory_lots
            SET qty_remaining = v_lot_remaining - v_consume_qty
            WHERE id = v_lot_id;

            v_remaining := v_remaining - v_consume_qty;
        END LOOP;
    END LOOP;
END $$;

-- ============================================================
-- ИТОГОВАЯ ПРОВЕРКА
-- ============================================================
SELECT
    (SELECT COUNT(*) FROM products)                 AS products,
    (SELECT COUNT(*) FROM marketplace_skus)         AS marketplace_skus,
    (SELECT COUNT(*) FROM purchases)                AS purchases,
    (SELECT COUNT(*) FROM inventory_lots)           AS inventory_lots,
    (SELECT COUNT(*) FROM sales)                    AS sales,
    (SELECT COUNT(*) FROM returns)                  AS returns,
    (SELECT COUNT(*) FROM expenses)                 AS expenses,
    (SELECT COUNT(*) FROM sale_lot_consumptions)    AS sale_lot_consumptions;
