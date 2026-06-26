USE DATABASE INSIGHTWAREHOUSE;
USE SCHEMA ANALYTICS;

-- Replace the URL with your S3 bucket and prefix.
-- For production use, prefer a Snowflake storage integration instead of inline credentials.
CREATE OR REPLACE STAGE OLIST_S3_STAGE
    URL = 's3://your-insightwarehouse-bucket/olist/processed/'
    FILE_FORMAT = OLIST_CSV_FORMAT;
