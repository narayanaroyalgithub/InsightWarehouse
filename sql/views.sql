USE DATABASE INSIGHTWAREHOUSE;
USE SCHEMA ANALYTICS;

CREATE OR REPLACE VIEW vw_sales_summary AS
SELECT
    COUNT(DISTINCT order_id) AS total_orders,
    COUNT(*) AS total_order_items,
    COUNT(DISTINCT customer_key) AS total_customers,
    COUNT(DISTINCT seller_key) AS total_sellers,
    SUM(sales_amount) AS total_revenue,
    SUM(freight_value) AS total_freight,
    SUM(total_item_amount) AS total_item_amount,
    AVG(review_score) AS avg_review_score
FROM fact_orders;

CREATE OR REPLACE VIEW vw_monthly_sales AS
SELECT
    d.year,
    d.month,
    d.month_name,
    COUNT(DISTINCT f.order_id) AS orders,
    SUM(f.quantity) AS units_sold,
    SUM(f.sales_amount) AS revenue,
    SUM(f.freight_value) AS freight,
    AVG(f.review_score) AS avg_review_score
FROM fact_orders f
JOIN dim_date d ON d.date_key = f.purchase_date_key
GROUP BY d.year, d.month, d.month_name;

CREATE OR REPLACE VIEW vw_customer_performance AS
SELECT
    c.customer_state,
    c.customer_city,
    COUNT(DISTINCT f.customer_key) AS customers,
    COUNT(DISTINCT f.order_id) AS orders,
    SUM(f.sales_amount) AS revenue,
    AVG(f.review_score) AS avg_review_score
FROM fact_orders f
JOIN dim_customer c ON c.customer_key = f.customer_key
GROUP BY c.customer_state, c.customer_city;

CREATE OR REPLACE VIEW vw_product_performance AS
SELECT
    p.category_name_english,
    COUNT(DISTINCT f.order_id) AS orders,
    SUM(f.quantity) AS units_sold,
    SUM(f.sales_amount) AS revenue,
    AVG(f.sales_amount) AS avg_item_price,
    AVG(f.review_score) AS avg_review_score
FROM fact_orders f
JOIN dim_product p ON p.product_key = f.product_key
GROUP BY p.category_name_english;

CREATE OR REPLACE VIEW vw_seller_performance AS
SELECT
    s.seller_id,
    s.seller_state,
    s.seller_city,
    COUNT(DISTINCT f.order_id) AS orders,
    SUM(f.quantity) AS units_sold,
    SUM(f.sales_amount) AS revenue,
    AVG(f.delivery_days) AS avg_delivery_days,
    AVG(f.review_score) AS avg_review_score
FROM fact_orders f
JOIN dim_seller s ON s.seller_key = f.seller_key
GROUP BY s.seller_id, s.seller_state, s.seller_city;

CREATE OR REPLACE VIEW vw_payment_analysis AS
SELECT
    primary_payment_type,
    max_installments,
    COUNT(DISTINCT order_id) AS orders,
    SUM(allocated_payment_value) AS payment_value,
    AVG(allocated_payment_value) AS avg_allocated_payment_value
FROM fact_orders
GROUP BY primary_payment_type, max_installments;

CREATE OR REPLACE VIEW vw_delivery_performance AS
SELECT
    order_status,
    COUNT(DISTINCT order_id) AS orders,
    AVG(delivery_days) AS avg_delivery_days,
    AVG(estimated_delivery_days) AS avg_estimated_delivery_days,
    AVG(delivery_days - estimated_delivery_days) AS avg_days_vs_estimate
FROM fact_orders
GROUP BY order_status;
