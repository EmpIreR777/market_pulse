-- Один SQL-запрос для отчётности EXPIM (market_pulse).
-- Параметры: :from_date, :to_date (опциональные, фильтр по sale_date).
-- Возвращает сводный отчёт по товарам: выручка, себестоимость (FIFO),
-- расходы, прибыль, маржинальность, остатки и стоимость остатков.
-- Продажи и остатки агрегируются отдельными CTE перед джойном,
-- чтобы избежать картезианского произведения (fan-out / N+1-подобная дубляжность).
WITH sales_in_period AS (
    SELECT
        s.id AS sale_id,
        s.product_id,
        s.qty * s.unit_price AS revenue
    FROM sales s
    WHERE (:from_date IS NULL OR s.sale_date >= :from_date)
      AND (:to_date IS NULL OR s.sale_date <= :to_date)
),
sale_costs AS (
    SELECT
        slc.sale_id,
        SUM(slc.cost) AS cost
    FROM sale_lot_consumptions slc
    GROUP BY slc.sale_id
),
sale_expenses AS (
    SELECT
        e.sale_id,
        SUM(e.commission + e.logistics + e.advertising) AS expenses
    FROM expenses e
    GROUP BY e.sale_id
),
sales_enriched AS (
    SELECT
        sip.sale_id,
        sip.product_id,
        sip.revenue,
        COALESCE(sc.cost, 0) AS cost,
        COALESCE(se.expenses, 0) AS expenses,
        sip.revenue - COALESCE(sc.cost, 0) - COALESCE(se.expenses, 0) AS profit
    FROM sales_in_period sip
    LEFT JOIN sale_costs sc ON sc.sale_id = sip.sale_id
    LEFT JOIN sale_expenses se ON se.sale_id = sip.sale_id
),
product_sales AS (
    SELECT
        product_id,
        COALESCE(SUM(revenue), 0) AS revenue,
        COALESCE(SUM(cost), 0) AS cost,
        COALESCE(SUM(expenses), 0) AS expenses,
        COALESCE(SUM(profit), 0) AS profit
    FROM sales_enriched
    GROUP BY product_id
),
product_inventory AS (
    SELECT
        product_id,
        COALESCE(SUM(qty_remaining), 0) AS qty_remaining,
        COALESCE(SUM(qty_remaining * unit_price), 0) AS inventory_cost
    FROM inventory_lots
    GROUP BY product_id
)
SELECT
    p.id AS product_id,
    p.name AS product_name,
    COALESCE(ps.revenue, 0) AS revenue,
    COALESCE(ps.cost, 0) AS cost,
    COALESCE(ps.expenses, 0) AS expenses,
    COALESCE(ps.profit, 0) AS profit,
    CASE
        WHEN COALESCE(ps.revenue, 0) > 0
        THEN ROUND(COALESCE(ps.profit, 0)::numeric / NULLIF(ps.revenue, 0) * 100, 2)
        ELSE 0
    END AS margin,
    COALESCE(pi.qty_remaining, 0) AS qty_remaining,
    COALESCE(pi.inventory_cost, 0) AS inventory_cost,
    COALESCE(ps.profit, 0) - COALESCE(pi.inventory_cost, 0) AS net_position
FROM products p
LEFT JOIN product_sales ps ON ps.product_id = p.id
LEFT JOIN product_inventory pi ON pi.product_id = p.id
ORDER BY profit DESC NULLS LAST;
