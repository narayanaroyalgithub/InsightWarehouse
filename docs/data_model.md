# Dimensional Data Model

```mermaid
erDiagram
    DIM_CUSTOMER ||--o{ FACT_ORDERS : places
    DIM_PRODUCT ||--o{ FACT_ORDERS : contains
    DIM_SELLER ||--o{ FACT_ORDERS : fulfills
    DIM_DATE ||--o{ FACT_ORDERS : purchased_on
    DIM_LOCATION ||--o{ FACT_ORDERS : customer_location

    DIM_CUSTOMER {
        varchar customer_key PK
        varchar customer_unique_id
        varchar customer_city
        varchar customer_state
    }
    DIM_PRODUCT {
        varchar product_key PK
        varchar category_name_english
        float product_weight_g
    }
    DIM_SELLER {
        varchar seller_key PK
        varchar seller_city
        varchar seller_state
    }
    DIM_DATE {
        number date_key PK
        date full_date
        number month
        number quarter
        number year
    }
    DIM_LOCATION {
        varchar location_key PK
        number zip_code_prefix
        varchar city
        varchar state
    }
    FACT_ORDERS {
        varchar order_key PK
        varchar order_id
        varchar customer_key FK
        varchar product_key FK
        varchar seller_key FK
        number purchase_date_key FK
        float sales_amount
        float freight_value
    }
```
