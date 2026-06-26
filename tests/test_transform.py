import pandas as pd

from etl.transform import transform_tables
from etl.validate import validate_tables


def test_transform_tables_builds_star_schema():
    raw = {
        "customers": pd.DataFrame(
            {
                "customer_id": ["cust-1"],
                "customer_unique_id": ["unique-1"],
                "customer_zip_code_prefix": [15213],
                "customer_city": ["pittsburgh"],
                "customer_state": ["PA"],
            }
        ),
        "orders": pd.DataFrame(
            {
                "order_id": ["order-1"],
                "customer_id": ["cust-1"],
                "order_status": ["delivered"],
                "order_purchase_timestamp": ["2018-01-01 10:00:00"],
                "order_approved_at": ["2018-01-01 11:00:00"],
                "order_delivered_carrier_date": ["2018-01-02 10:00:00"],
                "order_delivered_customer_date": ["2018-01-05 10:00:00"],
                "order_estimated_delivery_date": ["2018-01-08 00:00:00"],
            }
        ),
        "order_items": pd.DataFrame(
            {
                "order_id": ["order-1"],
                "order_item_id": [1],
                "product_id": ["prod-1"],
                "seller_id": ["seller-1"],
                "shipping_limit_date": ["2018-01-03 10:00:00"],
                "price": [100.0],
                "freight_value": [12.5],
            }
        ),
        "payments": pd.DataFrame(
            {
                "order_id": ["order-1"],
                "payment_sequential": [1],
                "payment_type": ["credit_card"],
                "payment_installments": [2],
                "payment_value": [112.5],
            }
        ),
        "reviews": pd.DataFrame(
            {
                "review_id": ["review-1"],
                "order_id": ["order-1"],
                "review_score": [5],
                "review_comment_title": [None],
                "review_comment_message": [None],
                "review_creation_date": ["2018-01-06 00:00:00"],
                "review_answer_timestamp": ["2018-01-06 12:00:00"],
            }
        ),
        "products": pd.DataFrame(
            {
                "product_id": ["prod-1"],
                "product_category_name": ["beleza_saude"],
                "product_name_lenght": [10],
                "product_description_lenght": [50],
                "product_photos_qty": [1],
                "product_weight_g": [300],
                "product_length_cm": [20],
                "product_height_cm": [10],
                "product_width_cm": [15],
            }
        ),
        "sellers": pd.DataFrame(
            {
                "seller_id": ["seller-1"],
                "seller_zip_code_prefix": [15213],
                "seller_city": ["pittsburgh"],
                "seller_state": ["PA"],
            }
        ),
        "geolocation": pd.DataFrame(
            {
                "geolocation_zip_code_prefix": [15213],
                "geolocation_lat": [40.44],
                "geolocation_lng": [-79.95],
                "geolocation_city": ["pittsburgh"],
                "geolocation_state": ["PA"],
            }
        ),
        "category_translation": pd.DataFrame(
            {
                "product_category_name": ["beleza_saude"],
                "product_category_name_english": ["health_beauty"],
            }
        ),
    }

    tables = transform_tables(raw)

    assert len(tables["fact_orders"]) == 1
    assert tables["fact_orders"].iloc[0]["sales_amount"] == 100.0
    assert tables["dim_product"].iloc[0]["category_name_english"] == "health_beauty"
    assert validate_tables(tables) == {}
