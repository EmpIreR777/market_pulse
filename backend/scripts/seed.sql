-- seed.sql — тестовые данные EXPIM (市场脉�д)
-- Применяется скриптом backend/apply_seed.py (idempotent, ON CONFLICT).
-- Не применяется через Alembic.

-- Products
INSERT INTO products (id, name, created_at) VALUES
    ('11111111-1111-1111-1111-111111111111', 'iPhone 15', NOW()),
    ('22222222-2222-2222-2222-222222222222', 'Samsung Galaxy S24', NOW()),
    ('33333333-3333-3333-3333-333333333333', 'Xiaomi Redmi Note 13', NOW())
ON CONFLICT (id) DO NOTHING;

-- Marketplace SKUs
INSERT INTO marketplace_skus (id, product_id, marketplace, external_sku) VALUES
    ('44444444-4444-4444-4444-444444444444', '11111111-1111-1111-1111-111111111111', 'ozon', 'IP15-001'),
    ('55555555-5555-5555-5555-555555555555', '11111111-1111-1111-1111-111111111111', 'wb', 'IP15-WB-001'),
    ('66666666-6666-6666-6666-666666666666', '22222222-2222-2222-2222-222222222222', 'ozon', 'S24-001'),
    ('77777777-7777-7777-7777-777777777777', '33333333-3333-3333-3333-333333333333', 'wb', 'RN13-WB-001')
ON CONFLICT (id) DO NOTHING;

-- Purchases (поступления)
INSERT INTO purchases (id, product_id, purchase_date, qty, price, external_id, created_at, updated_at) VALUES
    ('88888888-8888-8888-8888-888888888888', '11111111-1111-1111-1111-111111111111', '2025-01-10', 100, 5000, 'PUR-001', NOW(), NOW()),
    ('99999999-9999-9999-9999-999999999999', '22222222-2222-2222-2222-222222222222', '2025-01-12', 80, 40000, 'PUR-002', NOW(), NOW()),
    ('aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa', '33333333-3333-3333-3333-333333333333', '2025-01-15', 150, 15000, 'PUR-003', NOW(), NOW())
ON CONFLICT (external_id) DO NOTHING;

-- Inventory lots (остаточные лоты по FIFO)
INSERT INTO inventory_lots (id, purchase_id, product_id, qty_initial, qty_remaining, unit_price, purchase_date) VALUES
    ('bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb', '88888888-8888-8888-8888-888888888888', '11111111-1111-1111-1111-111111111111', 100, 60, 5000, '2025-01-10'),
    ('cccccccc-cccc-cccc-cccc-cccccccccccc', '99999999-9999-9999-9999-999999999999', '22222222-2222-2222-2222-222222222222', 80, 40, 40000, '2025-01-12'),
    ('dddddddd-dddd-dddd-dddd-dddddddddddd', 'aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa', '33333333-3333-3333-3333-333333333333', 150, 120, 15000, '2025-01-15')
ON CONFLICT (id) DO NOTHING;

-- Sales (продажи)
INSERT INTO sales (id, product_id, marketplace, sale_date, qty, unit_price, external_id, created_at, updated_at) VALUES
    ('eeeeeeee-eeee-eeee-eeee-eeeeeeeeeeee', '11111111-1111-1111-1111-111111111111', 'ozon', '2025-01-20', 40, 7000, 'SAL-001', NOW(), NOW()),
    ('ffffffff-ffff-ffff-ffff-ffffffffffff', '22222222-2222-2222-2222-222222222222', 'wb', '2025-01-21', 30, 55000, 'SAL-002', NOW(), NOW()),
    ('10101010-1010-1010-1010-101010101010', '33333333-3333-3333-3333-333333333333', 'ozon', '2025-01-22', 30, 22000, 'SAL-003', NOW(), NOW())
ON CONFLICT (external_id) DO NOTHING;

-- Returns (возвраты)
INSERT INTO returns (id, sale_id, return_date, qty, reason, external_id, created_at) VALUES
    ('20202020-2020-2020-2020-202020202020', 'eeeeeeee-eeee-eeee-eeee-eeeeeeeeeeee', '2025-01-25', 5, 'Брак', 'RET-001', NOW())
ON CONFLICT (external_id) DO NOTHING;

-- Expenses (расходы по продажам)
INSERT INTO expenses (id, sale_id, marketplace, product_id, commission, logistics, advertising, external_id, created_at) VALUES
    ('30303030-3030-3030-3030-303030303030', 'eeeeeeee-eeee-eeee-eeee-eeeeeeeeeeee', 'ozon', '11111111-1111-1111-1111-111111111111', 700, 150, 200, 'EXP-001', NOW()),
    ('40404040-4040-4040-4040-4040-4040-4040', 'ffffffff-ffff-ffff-ffff-ffffffffffff', 'wb', '22222222-2222-2222-2222-222222222222', 1100, 200, 300, 'EXP-002', NOW()),
    ('50505050-5050-5050-5050-505050505050', '10101010-1010-1010-1010-101010101010', 'ozon', '33333333-3333-3333-3333-333333333333', 440, 100, 150, 'EXP-003', NOW())
ON CONFLICT (external_id) DO NOTHING;

-- Sale lot consumptions (FIFO списания)
INSERT INTO sale_lot_consumptions (id, sale_id, lot_id, qty, unit_price, cost) VALUES
    ('60606060-6060-6060-6060-606060606060', 'eeeeeeee-eeee-eeee-eeee-eeeeeeeeeeee', 'bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb', 40, 5000, 200000),
    ('70707070-7070-7070-7070-707070707070', 'ffffffff-ffff-ffff-ffff-ffffffffffff', 'cccccccc-cccc-cccc-cccc-cccccccccccc', 30, 40000, 1200000),
    ('80808080-8080-8080-8080-808080808080', '10101010-1010-1010-1010-101010101010', 'dddddddd-dddd-dddd-dddd-dddddddddddd', 30, 15000, 450000)
ON CONFLICT (id) DO NOTHING;
