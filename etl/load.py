from __future__ import annotations

from pathlib import Path

import pandas as pd

from etl.config import PROCESSED_FILES, Settings


LOAD_ORDER = ["dim_date", "dim_location", "dim_customer", "dim_product", "dim_seller", "fact_orders"]


def write_processed_csvs(tables: dict[str, pd.DataFrame], processed_data_dir: Path) -> None:
    processed_data_dir.mkdir(parents=True, exist_ok=True)
    for table_name in LOAD_ORDER:
        filename = PROCESSED_FILES[table_name]
        tables[table_name].to_csv(processed_data_dir / filename, index=False)


def upload_processed_to_s3(processed_data_dir: Path, settings: Settings) -> None:
    if not settings.s3_bucket:
        raise ValueError("S3_BUCKET is required for S3 upload. Set it in .env.")
    try:
        import boto3
    except ImportError as exc:
        raise ImportError("boto3 is required for S3 upload. Run: pip install -r requirements.txt") from exc

    client = boto3.client("s3", region_name=settings.aws_region)
    for table_name in LOAD_ORDER:
        filename = PROCESSED_FILES[table_name]
        local_path = processed_data_dir / filename
        s3_key = f"{settings.s3_prefix}/{filename}"
        client.upload_file(str(local_path), settings.s3_bucket, s3_key)
        print(f"uploaded s3://{settings.s3_bucket}/{s3_key}")


def execute_snowflake_sql(settings: Settings, sql_paths: list[Path]) -> None:
    try:
        import snowflake.connector
    except ImportError as exc:
        raise ImportError(
            "snowflake-connector-python is required for Snowflake loading. Run: pip install -r requirements.txt"
        ) from exc

    required = {
        "SNOWFLAKE_ACCOUNT": settings.snowflake_account,
        "SNOWFLAKE_USER": settings.snowflake_user,
        "SNOWFLAKE_PASSWORD": settings.snowflake_password,
        "SNOWFLAKE_WAREHOUSE": settings.snowflake_warehouse,
    }
    missing = [name for name, value in required.items() if not value]
    if missing:
        raise ValueError(f"Missing Snowflake setting(s): {', '.join(missing)}")

    conn = snowflake.connector.connect(
        account=settings.snowflake_account,
        user=settings.snowflake_user,
        password=settings.snowflake_password,
        role=settings.snowflake_role,
        warehouse=settings.snowflake_warehouse,
        database=settings.snowflake_database,
        schema=settings.snowflake_schema,
    )
    try:
        with conn.cursor() as cur:
            for path in sql_paths:
                for statement in _split_sql(path.read_text(encoding="utf-8")):
                    cur.execute(statement)
                    print(f"executed: {statement[:80].replace(chr(10), ' ')}")
    finally:
        conn.close()


def _split_sql(sql: str) -> list[str]:
    statements: list[str] = []
    current: list[str] = []
    for line in sql.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("--"):
            continue
        current.append(line)
        if stripped.endswith(";"):
            statement = "\n".join(current).rstrip(";").strip()
            if statement:
                statements.append(statement)
            current = []
    if current:
        statements.append("\n".join(current).strip())
    return statements

