CREATE DATABASE IF NOT EXISTS INSIGHTWAREHOUSE;
CREATE SCHEMA IF NOT EXISTS INSIGHTWAREHOUSE.ANALYTICS;

USE DATABASE INSIGHTWAREHOUSE;
USE SCHEMA ANALYTICS;

CREATE OR REPLACE TABLE dim_date (
    date_key NUMBER PRIMARY KEY,
    full_date DATE,
    day NUMBER,
    month NUMBER,
    month_name VARCHAR,
    quarter NUMBER,
    year NUMBER,
    week_of_year NUMBER,
    day_of_week NUMBER,
    day_name VARCHAR,
    is_weekend BOOLEAN
);

CREATE OR REPLACE TABLE dim_location (
    location_key VARCHAR PRIMARY KEY,
    zip_code_prefix NUMBER,
    city VARCHAR,
    state VARCHAR,
    latitude FLOAT,
    longitude FLOAT
);

CREATE OR REPLACE TABLE dim_customer (
    customer_key VARCHAR PRIMARY KEY,
    customer_id VARCHAR,
    customer_unique_id VARCHAR,
    customer_zip_code_prefix NUMBER,
    customer_city VARCHAR,
    customer_state VARCHAR
);

CREATE OR REPLACE TABLE dim_product (
    product_key VARCHAR PRIMARY KEY,
    product_id VARCHAR,
    category_name VARCHAR,
    category_name_english VARCHAR,
    product_name_length NUMBER,
    product_description_length NUMBER,
    product_photos_qty NUMBER,
    product_weight_g FLOAT,
    product_length_cm FLOAT,
    product_height_cm FLOAT,
    product_width_cm FLOAT
);

CREATE OR REPLACE TABLE dim_seller (
    seller_key VARCHAR PRIMARY KEY,
    seller_id VARCHAR,
    seller_zip_code_prefix NUMBER,
    seller_city VARCHAR,
    seller_state VARCHAR
);

CREATE OR REPLACE TABLE fact_orders (
    order_key VARCHAR PRIMARY KEY,
    order_id VARCHAR,
    order_item_id NUMBER,
    customer_key VARCHAR,
    product_key VARCHAR,
    seller_key VARCHAR,
    purchase_date_key NUMBER,
    customer_location_key VARCHAR,
    order_status VARCHAR,
    order_purchase_timestamp TIMESTAMP_NTZ,
    order_approved_at TIMESTAMP_NTZ,
    order_delivered_carrier_date TIMESTAMP_NTZ,
    order_delivered_customer_date TIMESTAMP_NTZ,
    order_estimated_delivery_date TIMESTAMP_NTZ,
    shipping_limit_date TIMESTAMP_NTZ,
    quantity NUMBER,
    sales_amount FLOAT,
    freight_value FLOAT,
    total_item_amount FLOAT,
    payment_value FLOAT,
    allocated_payment_value FLOAT,
    primary_payment_type VARCHAR,
    payment_count NUMBER,
    max_installments NUMBER,
    review_score NUMBER,
    delivery_days NUMBER,
    estimated_delivery_days NUMBER
);
