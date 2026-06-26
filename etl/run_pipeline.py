from __future__ import annotations

import argparse
from pathlib import Path

from etl.config import get_settings
from etl.extract import read_raw_tables
from etl.load import LOAD_ORDER, execute_snowflake_sql, upload_processed_to_s3, write_processed_csvs
from etl.transform import transform_tables
from etl.validate import validate_tables


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the InsightWarehouse ETL pipeline.")
    parser.add_argument("--upload-s3", action="store_true", help="Upload processed warehouse CSVs to S3.")
    parser.add_argument("--load-snowflake", action="store_true", help="Execute Snowflake DDL, COPY, and views SQL.")
    args = parser.parse_args()

    settings = get_settings()
    raw_tables = read_raw_tables(settings.raw_data_dir)
    transformed = transform_tables(raw_tables)
    issues = validate_tables(transformed)
    if issues:
        for table_name, table_issues in issues.items():
            for issue in table_issues:
                print(f"[validation] {table_name}: {issue}")
        raise SystemExit("Validation failed. Fix source data or transformation logic before loading.")

    write_processed_csvs(transformed, settings.processed_data_dir)
    for table_name in LOAD_ORDER:
        print(f"{table_name}: {len(transformed[table_name]):,} rows")

    if args.upload_s3:
        upload_processed_to_s3(settings.processed_data_dir, settings)

    if args.load_snowflake:
        sql_paths = [
            Path("snowflake/file_format.sql"),
            Path("snowflake/stage.sql"),
            Path("sql/schema.sql"),
            Path("snowflake/copy_into.sql"),
            Path("sql/views.sql"),
        ]
        execute_snowflake_sql(settings, sql_paths)


if __name__ == "__main__":
    main()

