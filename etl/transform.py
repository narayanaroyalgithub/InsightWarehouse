from __future__ import annotations

import hashlib

import pandas as pd


def _clean_text(series: pd.Series) -> pd.Series:
    return series.astype("string").str.strip().str.lower().replace({"": pd.NA})


def _to_number(series: pd.Series) -> pd.Series:
    return pd.to_numeric(series, errors="coerce")


def _to_ts(series: pd.Series) -> pd.Series:
    return pd.to_datetime(series, errors="coerce")


def _date_key(series: pd.Series) -> pd.Series:
    return pd.to_datetime(series, errors="coerce").dt.strftime("%Y%m%d").astype("Int64")


def _hash_key(*values: object) -> str:
    raw = "|".join("" if pd.isna(value) else str(value) for value in values)
    return hashlib.md5(raw.encode("utf-8")).hexdigest()


def transform_tables(raw: dict[str, pd.DataFrame]) -> dict[str, pd.DataFrame]:
    customers = raw["customers"].copy()
    orders = raw["orders"].copy()
    order_items = raw["order_items"].copy()
    payments = raw["payments"].copy()
    reviews = raw["reviews"].copy()
    products = raw["products"].copy()
    sellers = raw["sellers"].copy()
    geolocation = raw["geolocation"].copy()
    translation = raw["category_translation"].copy()

    dim_location = build_dim_location(geolocation, customers, sellers)
    dim_customer = build_dim_customer(customers)
    dim_product = build_dim_product(products, translation)
    dim_seller = build_dim_seller(sellers)
    order_payment = build_order_payment_summary(payments)
    order_review = build_order_review_summary(reviews)
    fact_orders = build_fact_orders(
        orders,
        order_items,
        customers,
        products,
        sellers,
        order_payment,
        order_review,
    )
    dim_date = build_dim_date(orders)

    tables = {
        "dim_customer": dim_customer,
        "dim_product": dim_product,
        "dim_seller": dim_seller,
        "dim_location": dim_location,
        "dim_date": dim_date,
        "fact_orders": fact_orders,
    }
    return tables


def build_dim_customer(customers: pd.DataFrame) -> pd.DataFrame:
    out = pd.DataFrame(
        {
            "customer_key": _clean_text(customers["customer_id"]),
            "customer_id": _clean_text(customers["customer_id"]),
            "customer_unique_id": _clean_text(customers["customer_unique_id"]),
            "customer_zip_code_prefix": _to_number(customers["customer_zip_code_prefix"]).astype("Int64"),
            "customer_city": _clean_text(customers["customer_city"]),
            "customer_state": _clean_text(customers["customer_state"]).str.upper(),
        }
    )
    return out.dropna(subset=["customer_key"]).drop_duplicates("customer_key")


def build_dim_product(products: pd.DataFrame, translation: pd.DataFrame) -> pd.DataFrame:
    translated = products.merge(translation, on="product_category_name", how="left")
    out = pd.DataFrame(
        {
            "product_key": _clean_text(translated["product_id"]),
            "product_id": _clean_text(translated["product_id"]),
            "category_name": _clean_text(translated["product_category_name"]),
            "category_name_english": _clean_text(translated["product_category_name_english"]).fillna("unknown"),
            "product_name_length": _to_number(translated["product_name_lenght"]).astype("Int64"),
            "product_description_length": _to_number(translated["product_description_lenght"]).astype("Int64"),
            "product_photos_qty": _to_number(translated["product_photos_qty"]).astype("Int64"),
            "product_weight_g": _to_number(translated["product_weight_g"]),
            "product_length_cm": _to_number(translated["product_length_cm"]),
            "product_height_cm": _to_number(translated["product_height_cm"]),
            "product_width_cm": _to_number(translated["product_width_cm"]),
        }
    )
    return out.dropna(subset=["product_key"]).drop_duplicates("product_key")


def build_dim_seller(sellers: pd.DataFrame) -> pd.DataFrame:
    out = pd.DataFrame(
        {
            "seller_key": _clean_text(sellers["seller_id"]),
            "seller_id": _clean_text(sellers["seller_id"]),
            "seller_zip_code_prefix": _to_number(sellers["seller_zip_code_prefix"]).astype("Int64"),
            "seller_city": _clean_text(sellers["seller_city"]),
            "seller_state": _clean_text(sellers["seller_state"]).str.upper(),
        }
    )
    return out.dropna(subset=["seller_key"]).drop_duplicates("seller_key")


def build_dim_location(
    geolocation: pd.DataFrame,
    customers: pd.DataFrame,
    sellers: pd.DataFrame,
) -> pd.DataFrame:
    geo = geolocation.rename(
        columns={
            "geolocation_zip_code_prefix": "zip_code_prefix",
            "geolocation_lat": "latitude",
            "geolocation_lng": "longitude",
            "geolocation_city": "city",
            "geolocation_state": "state",
        }
    )
    geo["city"] = _clean_text(geo["city"])
    geo["state"] = _clean_text(geo["state"]).str.upper()
    geo["zip_code_prefix"] = _to_number(geo["zip_code_prefix"]).astype("Int64")
    geo["latitude"] = _to_number(geo["latitude"])
    geo["longitude"] = _to_number(geo["longitude"])

    out = (
        geo.groupby(["zip_code_prefix", "city", "state"], dropna=False)
        .agg(latitude=("latitude", "mean"), longitude=("longitude", "mean"))
        .reset_index()
    )

    customer_locations = customers[["customer_zip_code_prefix", "customer_city", "customer_state"]].rename(
        columns={
            "customer_zip_code_prefix": "zip_code_prefix",
            "customer_city": "city",
            "customer_state": "state",
        }
    )
    seller_locations = sellers[["seller_zip_code_prefix", "seller_city", "seller_state"]].rename(
        columns={
            "seller_zip_code_prefix": "zip_code_prefix",
            "seller_city": "city",
            "seller_state": "state",
        }
    )
    business_locations = pd.concat([customer_locations, seller_locations], ignore_index=True)
    business_locations["zip_code_prefix"] = _to_number(business_locations["zip_code_prefix"]).astype("Int64")
    business_locations["city"] = _clean_text(business_locations["city"])
    business_locations["state"] = _clean_text(business_locations["state"]).str.upper()

    out = pd.concat([out, business_locations], ignore_index=True)
    out = out.drop_duplicates(["zip_code_prefix", "city", "state"]).reset_index(drop=True)
    out["location_key"] = [
        _hash_key(row.zip_code_prefix, row.city, row.state) for row in out.itertuples(index=False)
    ]
    return out[["location_key", "zip_code_prefix", "city", "state", "latitude", "longitude"]]


def build_order_payment_summary(payments: pd.DataFrame) -> pd.DataFrame:
    payments = payments.copy()
    payments["payment_value"] = _to_number(payments["payment_value"])
    payments["payment_installments"] = _to_number(payments["payment_installments"])
    payments["payment_type"] = _clean_text(payments["payment_type"])

    primary_type = (
        payments.sort_values(["order_id", "payment_value"], ascending=[True, False])
        .drop_duplicates("order_id")[["order_id", "payment_type"]]
        .rename(columns={"payment_type": "primary_payment_type"})
    )
    summary = (
        payments.groupby("order_id")
        .agg(
            payment_value=("payment_value", "sum"),
            payment_count=("payment_sequential", "count"),
            max_installments=("payment_installments", "max"),
        )
        .reset_index()
        .merge(primary_type, on="order_id", how="left")
    )
    summary["order_id"] = _clean_text(summary["order_id"])
    return summary


def build_order_review_summary(reviews: pd.DataFrame) -> pd.DataFrame:
    reviews = reviews.copy()
    reviews["review_creation_date"] = _to_ts(reviews["review_creation_date"])
    reviews = reviews.sort_values(["order_id", "review_creation_date"]).drop_duplicates("order_id", keep="last")
    return pd.DataFrame(
        {
            "order_id": _clean_text(reviews["order_id"]),
            "review_score": _to_number(reviews["review_score"]).astype("Int64"),
            "review_creation_date": _to_ts(reviews["review_creation_date"]),
            "review_answer_timestamp": _to_ts(reviews["review_answer_timestamp"]),
        }
    )


def build_fact_orders(
    orders: pd.DataFrame,
    order_items: pd.DataFrame,
    customers: pd.DataFrame,
    products: pd.DataFrame,
    sellers: pd.DataFrame,
    order_payment: pd.DataFrame,
    order_review: pd.DataFrame,
) -> pd.DataFrame:
    item_counts = order_items.groupby("order_id").agg(order_item_count=("order_item_id", "count")).reset_index()
    fact = (
        order_items.merge(orders, on="order_id", how="inner")
        .merge(customers[["customer_id", "customer_zip_code_prefix", "customer_city", "customer_state"]], on="customer_id", how="left")
        .merge(products[["product_id"]], on="product_id", how="inner")
        .merge(sellers[["seller_id"]], on="seller_id", how="inner")
        .merge(order_payment, on="order_id", how="left")
        .merge(order_review, on="order_id", how="left")
        .merge(item_counts, on="order_id", how="left")
    )

    fact["order_key"] = [_hash_key(row.order_id, row.order_item_id) for row in fact.itertuples(index=False)]
    fact["purchase_date_key"] = _date_key(fact["order_purchase_timestamp"])
    fact["customer_key"] = _clean_text(fact["customer_id"])
    fact["product_key"] = _clean_text(fact["product_id"])
    fact["seller_key"] = _clean_text(fact["seller_id"])
    fact["customer_location_key"] = [
        _hash_key(row.customer_zip_code_prefix, row.customer_city, str(row.customer_state).upper())
        for row in fact.itertuples(index=False)
    ]

    fact["price"] = _to_number(fact["price"]).fillna(0)
    fact["freight_value"] = _to_number(fact["freight_value"]).fillna(0)
    fact["quantity"] = 1
    fact["payment_value"] = _to_number(fact["payment_value"]).fillna(0)
    fact["order_item_count"] = _to_number(fact["order_item_count"]).replace(0, pd.NA).fillna(1)
    fact["allocated_payment_value"] = fact["payment_value"] / fact["order_item_count"]
    fact["sales_amount"] = fact["price"]
    fact["total_item_amount"] = fact["price"] + fact["freight_value"]

    for col in [
        "order_purchase_timestamp",
        "order_approved_at",
        "order_delivered_carrier_date",
        "order_delivered_customer_date",
        "order_estimated_delivery_date",
        "shipping_limit_date",
    ]:
        fact[col] = _to_ts(fact[col])

    fact["delivery_days"] = (
        fact["order_delivered_customer_date"] - fact["order_purchase_timestamp"]
    ).dt.days.astype("Int64")
    fact["estimated_delivery_days"] = (
        fact["order_estimated_delivery_date"] - fact["order_purchase_timestamp"]
    ).dt.days.astype("Int64")

    columns = [
        "order_key",
        "order_id",
        "order_item_id",
        "customer_key",
        "product_key",
        "seller_key",
        "purchase_date_key",
        "customer_location_key",
        "order_status",
        "order_purchase_timestamp",
        "order_approved_at",
        "order_delivered_carrier_date",
        "order_delivered_customer_date",
        "order_estimated_delivery_date",
        "shipping_limit_date",
        "quantity",
        "sales_amount",
        "freight_value",
        "total_item_amount",
        "payment_value",
        "allocated_payment_value",
        "primary_payment_type",
        "payment_count",
        "max_installments",
        "review_score",
        "delivery_days",
        "estimated_delivery_days",
    ]
    return fact[columns].drop_duplicates("order_key")


def build_dim_date(orders: pd.DataFrame) -> pd.DataFrame:
    dates = pd.to_datetime(orders["order_purchase_timestamp"], errors="coerce").dropna().dt.date.drop_duplicates()
    out = pd.DataFrame({"full_date": pd.to_datetime(dates)})
    out["date_key"] = out["full_date"].dt.strftime("%Y%m%d").astype("int64")
    out["day"] = out["full_date"].dt.day
    out["month"] = out["full_date"].dt.month
    out["month_name"] = out["full_date"].dt.month_name()
    out["quarter"] = out["full_date"].dt.quarter
    out["year"] = out["full_date"].dt.year
    out["week_of_year"] = out["full_date"].dt.isocalendar().week.astype("int64")
    out["day_of_week"] = out["full_date"].dt.dayofweek + 1
    out["day_name"] = out["full_date"].dt.day_name()
    out["is_weekend"] = out["day_of_week"].isin([6, 7])
    return out.sort_values("date_key").reset_index(drop=True)

