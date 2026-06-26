from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

try:
    from dotenv import load_dotenv
except ImportError:
    def load_dotenv() -> None:
        return None


load_dotenv()


RAW_FILES = {
    "customers": "olist_customers_dataset.csv",
    "orders": "olist_orders_dataset.csv",
    "order_items": "olist_order_items_dataset.csv",
    "payments": "olist_order_payments_dataset.csv",
    "reviews": "olist_order_reviews_dataset.csv",
    "products": "olist_products_dataset.csv",
    "sellers": "olist_sellers_dataset.csv",
    "geolocation": "olist_geolocation_dataset.csv",
    "category_translation": "product_category_name_translation.csv",
}


PROCESSED_FILES = {
    "dim_customer": "dim_customer.csv",
    "dim_product": "dim_product.csv",
    "dim_seller": "dim_seller.csv",
    "dim_location": "dim_location.csv",
    "dim_date": "dim_date.csv",
    "fact_orders": "fact_orders.csv",
}


@dataclass(frozen=True)
class Settings:
    raw_data_dir: Path
    processed_data_dir: Path
    aws_region: str
    s3_bucket: str | None
    s3_prefix: str
    snowflake_account: str | None
    snowflake_user: str | None
    snowflake_password: str | None
    snowflake_role: str | None
    snowflake_warehouse: str | None
    snowflake_database: str
    snowflake_schema: str
    snowflake_stage: str


def get_settings() -> Settings:
    return Settings(
        raw_data_dir=Path(os.getenv("RAW_DATA_DIR", "data/raw")),
        processed_data_dir=Path(os.getenv("PROCESSED_DATA_DIR", "data/processed")),
        aws_region=os.getenv("AWS_REGION", "us-east-1"),
        s3_bucket=os.getenv("S3_BUCKET"),
        s3_prefix=os.getenv("S3_PREFIX", "olist/processed").strip("/"),
        snowflake_account=os.getenv("SNOWFLAKE_ACCOUNT"),
        snowflake_user=os.getenv("SNOWFLAKE_USER"),
        snowflake_password=os.getenv("SNOWFLAKE_PASSWORD"),
        snowflake_role=os.getenv("SNOWFLAKE_ROLE"),
        snowflake_warehouse=os.getenv("SNOWFLAKE_WAREHOUSE"),
        snowflake_database=os.getenv("SNOWFLAKE_DATABASE", "INSIGHTWAREHOUSE"),
        snowflake_schema=os.getenv("SNOWFLAKE_SCHEMA", "ANALYTICS"),
        snowflake_stage=os.getenv("SNOWFLAKE_STAGE", "OLIST_S3_STAGE"),
    )

