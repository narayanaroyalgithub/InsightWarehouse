# InsightWarehouse Architecture

```mermaid
flowchart TD
    A["Olist Transactional CSV Files"] --> B["Python ETL Pipeline"]
    B --> C["Data Cleaning and Validation"]
    C --> D["Processed Warehouse CSVs"]
    D --> E["AWS S3 Bucket"]
    E --> F["Snowflake External Stage"]
    F --> G["Snowflake Tables"]
    G --> H["Star Schema"]
    H --> I["SQL Views and Business KPIs"]
    I --> J["Analytical Reporting Layer"]
```

The project separates ingestion, cloud staging, warehouse loading, dimensional modeling, and reporting views.
