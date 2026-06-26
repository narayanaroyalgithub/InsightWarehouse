# InsightWarehouse

InsightWarehouse is a cloud data warehousing portfolio project built with Python, AWS S3, Snowflake, and SQL. It transforms the normalized Olist Brazilian E-Commerce dataset into a dimensional warehouse designed for analytical reporting.

## Project Goals

- Explore normalized e-commerce transactional data.
- Build a repeatable Python ETL workflow.
- Transform Olist data into a star schema.
- Stage processed data in AWS S3.
- Load warehouse-ready tables into Snowflake.
- Create reusable SQL views for business KPIs and reporting.

## Repository Structure

```text
InsightWarehouse/
├── data/
│   ├── raw/
│   └── processed/
├── etl/
│   ├── extract.py
│   ├── transform.py
│   ├── validate.py
│   ├── load.py
│   └── run_pipeline.py
├── sql/
│   ├── schema.sql
│   ├── views.sql
│   └── analytics.sql
├── snowflake/
│   ├── file_format.sql
│   ├── stage.sql
│   └── copy_into.sql
├── docs/
│   ├── architecture.md
│   └── data_model.md
├── scripts/
│   └── prepare_data.py
└── tests/
```

## Dataset

This project uses the Olist Brazilian E-Commerce Public Dataset. Raw CSV files are not committed because they are large.

Expected files:

- `olist_customers_dataset.csv`
- `olist_geolocation_dataset.csv`
- `olist_order_items_dataset.csv`
- `olist_order_payments_dataset.csv`
- `olist_order_reviews_dataset.csv`
- `olist_orders_dataset.csv`
- `olist_products_dataset.csv`
- `olist_sellers_dataset.csv`
- `product_category_name_translation.csv`

## Data Setup

This project uses the Brazilian E-Commerce Public Dataset by Olist. Follow the steps below to set up the data for the pipeline.

### 1. Download the Dataset
Download the dataset archive directly from Kaggle:
* **Dataset Link:** [Brazilian E-Commerce Public Dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce?resource=download)

### 2. Extract and Prepare the Data
You do not need to manually unzip the files. Run the preparation script provided in the repository, pointing it to your downloaded `.zip` archive:

```bash
python scripts/prepare_data.py "/path/to/archive (1).zip"

If your machine uses `python3`, replace `python` with `python3`.

## Local Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Run the ETL locally:

```bash
python -m etl.run_pipeline
```

This writes warehouse-ready CSVs into `data/processed`.

## Star Schema

The ETL creates:

- `dim_customer`
- `dim_product`
- `dim_seller`
- `dim_location`
- `dim_date`
- `fact_orders`

The fact table is built at order-item grain and includes sales amount, freight value, allocated payment value, payment type, review score, and delivery metrics.

## AWS S3 Staging

Set these values in `.env`:

```text
AWS_REGION=us-east-1
S3_BUCKET=your-insightwarehouse-bucket
S3_PREFIX=olist/processed
```

Upload processed files:

```bash
python -m etl.run_pipeline --upload-s3
```

## Snowflake Loading

Update `snowflake/stage.sql` with your S3 bucket path and configure Snowflake storage access.

Then run:

```bash
python -m etl.run_pipeline --upload-s3 --load-snowflake
```

You can also execute SQL manually in this order:

```text
snowflake/file_format.sql
snowflake/stage.sql
sql/schema.sql
snowflake/copy_into.sql
sql/views.sql
```

## Reporting Views

The project includes reusable Snowflake views:

- `vw_sales_summary`
- `vw_monthly_sales`
- `vw_customer_performance`
- `vw_product_performance`
- `vw_seller_performance`
- `vw_payment_analysis`
- `vw_delivery_performance`

## Tests

```bash
pytest
```

## GitHub Push Commands

Use these commands after unzipping the project:

```bash
cd InsightWarehouse
git init
git add .
git commit -m "Initial InsightWarehouse project"
git branch -M main
git remote add origin https://github.com/narayanaroyalgithub/InsightWarehouse.git
git push -u origin main
```

If the GitHub repository does not exist yet, create an empty repository named `InsightWarehouse` at:

[https://github.com/new](https://github.com/new)

## Resume Context

This project supports portfolio discussion around automated data workflows, AWS S3 staging, Snowflake warehouse loading, dimensional modeling, and reusable analytical SQL views. The Olist dataset is smaller than enterprise-scale workloads, but the architecture mirrors production analytics engineering patterns.
