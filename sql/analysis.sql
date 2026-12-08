
-- 1. Overselling analysis
CREATE VIEW IF NOT EXISTS oversold_products AS
SELECT
    p.product_id,
    p.product_name,
    SUM(oi.quantity - oi.stock_at_attempt) AS oversold_units,
    COUNT(*) AS rejected_attempts
FROM order_items oi
JOIN orders o ON oi.order_id = o.order_id
JOIN products p ON oi.product_id = p.product_id
WHERE o.status = 'rejected'
  AND oi.quantity > oi.stock_at_attempt
GROUP BY p.product_id, p.product_name;


-- 2. Sales by product using a CTE
WITH product_sales AS (
    SELECT
        p.product_id,
        p.product_name,
        SUM(oi.quantity) AS units_sold,
        SUM(oi.quantity * oi.unit_price) AS total_sales
    FROM products p
    JOIN order_items oi ON p.product_id = oi.product_id
    JOIN orders o ON oi.order_id = o.order_id
    WHERE o.status = 'placed'
    GROUP BY p.product_id, p.product_name
)
SELECT *
FROM product_sales
ORDER BY total_sales DESC
LIMIT 10;


-- 3. Product ranking using a window function
WITH product_sales AS (
    SELECT
        p.product_id,
        p.product_name,
        SUM(oi.quantity * oi.unit_price) AS total_sales
    FROM products p
    JOIN order_items oi ON p.product_id = oi.product_id
    JOIN orders o ON oi.order_id = o.order_id
    WHERE o.status = 'placed'
    GROUP BY p.product_id, p.product_name
)
SELECT
    product_name,
    total_sales,
    RANK() OVER (ORDER BY total_sales DESC) AS sales_rank
FROM product_sales
LIMIT 10;


-- 4. Sales by category
SELECT
    p.category,
    SUM(oi.quantity) AS units_sold,
    ROUND(SUM(oi.quantity * oi.unit_price), 2) AS revenue
FROM products p
JOIN order_items oi ON p.product_id = oi.product_id
JOIN orders o ON oi.order_id = o.order_id
WHERE o.status = 'placed'
GROUP BY p.category
ORDER BY revenue DESC;


-- 5. Holiday sales versus normal-day sales
SELECT
    CASE
        WHEN h.holiday_date IS NOT NULL THEN 'Holiday'
        ELSE 'Normal Day'
    END AS day_type,
    COUNT(DISTINCT o.order_id) AS total_orders,
    SUM(oi.quantity) AS units_sold,
    ROUND(SUM(oi.quantity * oi.unit_price), 2) AS revenue
FROM orders o
JOIN order_items oi ON o.order_id = oi.order_id
LEFT JOIN holidays h ON o.order_date = h.holiday_date
WHERE o.status = 'placed'
GROUP BY day_type;


-- 6. Indexes for faster queries
CREATE INDEX IF NOT EXISTS idx_orders_date
ON orders(order_date);

CREATE INDEX IF NOT EXISTS idx_orders_status
ON orders(status);

CREATE INDEX IF NOT EXISTS idx_order_items_product
ON order_items(product_id);

CREATE INDEX IF NOT EXISTS idx_products_category
ON products(category);
