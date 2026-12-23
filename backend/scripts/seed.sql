-- seed.sql — тестовые данные EXPIM по ТЗ задания №2
-- Применяется скриптом backend/scripts/apply_seed.py (idempotent, ON CONFLICT).
-- Не применяется через Alembic.

-- Products (Товар А, Товар Б)
INSERT INTO products (id, name, created_at) VALUES
    ('11111111-1111-1111-1111-111111111111', 'Товар А', NOW()),
    ('22222222-2222-2222-2222-222222222222', 'Товар Б', NOW())
ON CONFLICT (id) DO NOTHING;

-- Marketplace SKUs
INSERT INTO marketplace_skus (id, product_id, marketplace, external_sku) VALUES
    ('33333333-3333-3333-3333-333333333333', '11111111-1111-1111-1111-111111111111', 'ozon', 'A-OZ-001'),
    ('44444444-4444-4444-4444-444444444444', '11111111-1111-1111-1111-111111111111', 'wb', 'A-WB-001'),
    ('55555555-5555-5555-5555-555555555555', '22222222-2222-2222-2222-222222222222', 'ozon', 'B-OZ-001')
ON CONFLICT (id) DO NOTHING;

-- Purchases (поступления по ТЗ)
INSERT INTO purchases (id, product_id, purchase_date, qty, price, external_id, created_at, updated_at) VALUES
    ('66666666-6666-6666-6666-666666666666', '11111111-1111-1111-1111-111111111111', '2025-12-01', 1, 800, 'PUR-001', NOW(), NOW()),
    ('77777777-7777-7777-7777-777777777777', '11111111-1111-1111-1111-111111111111', '2025-12-03', 3, 1000, 'PUR-002', NOW(), NOW()),
    ('88888888-8888-8888-8888-888888888888', '22222222-2222-2222-2222-222222222222', '2025-12-04', 5, 600, 'PUR-003', NOW(), NOW())
ON CONFLICT (external_id) DO NOTHING;

-- Inventory lots (FIFO лоты по закупкам)
INSERT INTO inventory_lots (id, purchase_id, product_id, qty_initial, qty_remaining, unit_price, purchase_date) VALUES
    ('99999999-9999-9999-9999-999999999999', '66666666-6666-6666-6666-666666666666', '11111111-1111-1111-1111-111111111111', 1, 0, 800, '2025-12-01'),
    ('aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa', '77777777-7777-7777-7777-777777777777', '11111111-1111-1111-1111-111111111111', 3, 1, 1000, '2025-12-03'),
    ('bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb', '88888888-8888-8888-8888-888888888888', '22222222-2222-2222-2222-222222222222', 5, 3, 600, '2025-12-04')
ON CONFLICT (id) DO NOTHING;

-- Sales (продажи по ТЗ)
INSERT INTO sales (id, product_id, marketplace, sale_date, qty, unit_price, external_id, created_at, updated_at) VALUES
    ('cccccccc-cccc-cccc-cccc-cccccccccccc', '11111111-1111-1111-1111-111111111111', 'ozon', '2025-12-05', 2, 1500, 'SAL-001', NOW(), NOW()),
    ('dddddddd-dddd-dddd-dddd-dddddddddddd', '11111111-1111-1111-1111-111111111111', 'wb', '2025-12-06', 1, 1500, 'SAL-002', NOW(), NOW()),
    ('eeeeeeee-eeee-eeee-eeee-eeeeeeeeeeee', '22222222-2222-2222-2222-222222222222', 'ozon', '2025-12-07', 2, 1200, 'SAL-003', NOW(), NOW())
ON CONFLICT (external_id) DO NOTHING;

-- Expenses (расходы по ТЗ)
INSERT INTO expenses (id, sale_id, marketplace, product_id, commission, logistics, advertising, external_id, created_at) VALUES
    ('ffffffff-ffff-ffff-ffff-ffffffffffff', 'cccccccc-cccc-cccc-cccc-cccccccccccc', 'ozon', '11111111-1111-1111-1111-111111111111', 300, 100, 150, 'EXP-001', NOW()),
    ('10101010-1010-1010-1010-101010101010', 'dddddddd-dddd-dddd-dddd-dddddddddddd', 'wb', '11111111-1111-1111-1111-111111111111', 150, 50, 100, 'EXP-002', NOW()),
    ('20202020-2020-2020-2020-202020202020', 'eeeeeeee-eeee-eeee-eeee-eeeeeeeeeeee', 'ozon', '22222222-2222-2222-2222-222222222222', 240, 120, 80, 'EXP-003', NOW())
ON CONFLICT (external_id) DO NOTHING;

-- Sale lot consumptions (FIFO списания)
INSERT INTO sale_lot_consumptions (id, sale_id, lot_id, qty, unit_price, cost) VALUES
    ('30303030-3030-3030-3030-303030303030', 'cccccccc-cccc-cccc-cccc-cccccccccccc', '99999999-9999-9999-9999-999999999999', 1, 800, 800),
    ('60606060-6060-6060-6060-606060606060', 'cccccccc-cccc-cccc-cccc-cccccccccccc', 'aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa', 1, 1000, 1000),
    ('40404040-4040-4040-4040-404040404040', 'dddddddd-dddd-dddd-dddd-dddddddddddd', 'aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa', 1, 1000, 1000),
    ('50505050-5050-5050-5050-505050505050', 'eeeeeeee-eeee-eeee-eeee-eeeeeeeeeeee', 'bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb', 2, 600, 1200)
ON CONFLICT (id) DO NOTHING;
