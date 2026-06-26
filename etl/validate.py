from __future__ import annotations

import pandas as pd


PRIMARY_KEYS = {
    "dim_customer": "customer_key",
    "dim_product": "product_key",
    "dim_seller": "seller_key",
    "dim_location": "location_key",
    "dim_date": "date_key",
    "fact_orders": "order_key",
}


def validate_tables(tables: dict[str, pd.DataFrame]) -> dict[str, list[str]]:
    issues: dict[str, list[str]] = {name: [] for name in tables}

    for table_name, key in PRIMARY_KEYS.items():
        df = tables[table_name]
        if df[key].isna().any():
            issues[table_name].append(f"{key} contains null values")
        duplicate_count = int(df[key].duplicated().sum())
        if duplicate_count:
            issues[table_name].append(f"{key} contains {duplicate_count} duplicate value(s)")

    _check_fk(tables, issues, "fact_orders", "customer_key", "dim_customer", "customer_key")
    _check_fk(tables, issues, "fact_orders", "product_key", "dim_product", "product_key")
    _check_fk(tables, issues, "fact_orders", "seller_key", "dim_seller", "seller_key")
    _check_fk(tables, issues, "fact_orders", "purchase_date_key", "dim_date", "date_key")
    _check_fk(tables, issues, "fact_orders", "customer_location_key", "dim_location", "location_key")

    if (tables["fact_orders"]["sales_amount"] < 0).any():
        issues["fact_orders"].append("sales_amount contains negative values")
    if (tables["fact_orders"]["freight_value"] < 0).any():
        issues["fact_orders"].append("freight_value contains negative values")

    return {table: table_issues for table, table_issues in issues.items() if table_issues}


def _check_fk(
    tables: dict[str, pd.DataFrame],
    issues: dict[str, list[str]],
    child_table: str,
    child_column: str,
    parent_table: str,
    parent_column: str,
) -> None:
    child_values = tables[child_table][child_column].dropna()
    parent_values = set(tables[parent_table][parent_column].dropna())
    invalid = int((~child_values.isin(parent_values)).sum())
    if invalid:
        issues[child_table].append(
            f"{child_column} has {invalid} value(s) missing from {parent_table}.{parent_column}"
        )

