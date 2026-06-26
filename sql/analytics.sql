-- Monthly revenue trend
SELECT year, month, month_name, orders, revenue
FROM vw_monthly_sales
ORDER BY year, month;

-- Top product categories by revenue
SELECT category_name_english, orders, units_sold, revenue, avg_review_score
FROM vw_product_performance
ORDER BY revenue DESC
LIMIT 20;

-- Top sellers by revenue
SELECT seller_id, seller_state, seller_city, orders, revenue, avg_delivery_days, avg_review_score
FROM vw_seller_performance
ORDER BY revenue DESC
LIMIT 20;

-- Customer geography summary
SELECT customer_state, customer_city, customers, orders, revenue
FROM vw_customer_performance
ORDER BY revenue DESC
LIMIT 20;

-- Payment method distribution
SELECT primary_payment_type, orders, payment_value
FROM vw_payment_analysis
ORDER BY payment_value DESC;
