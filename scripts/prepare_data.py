from __future__ import annotations

import argparse
import zipfile
from pathlib import Path


FILES = [
    "olist_customers_dataset.csv",
    "olist_geolocation_dataset.csv",
    "olist_order_items_dataset.csv",
    "olist_order_payments_dataset.csv",
    "olist_order_reviews_dataset.csv",
    "olist_orders_dataset.csv",
    "olist_products_dataset.csv",
    "olist_sellers_dataset.csv",
    "product_category_name_translation.csv",
]


def main() -> None:
    parser = argparse.ArgumentParser(description="Extract Olist CSV files into data/raw.")
    parser.add_argument("zip_path", help="Path to archive.zip containing Olist CSV files.")
    parser.add_argument("--output-dir", default="data/raw", help="Directory for extracted CSV files.")
    args = parser.parse_args()

    zip_path = Path(args.zip_path)
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    with zipfile.ZipFile(zip_path) as archive:
        names = set(archive.namelist())
        for filename in FILES:
            if filename not in names:
                raise FileNotFoundError(f"{filename} was not found in {zip_path}")
            target = output_dir / filename
            target.write_bytes(archive.read(filename))
            print(f"extracted {target}")


if __name__ == "__main__":
    main()
