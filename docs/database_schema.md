
# AgriRoute AI – Database Schema Documentation

## 1. Project Overview

AgriRoute AI is a historical agricultural mandi price analysis project focused on Maharashtra, India.

The database stores cleaned historical mandi price records for three crops:

- Onion
- Tomato
- Potato

**Historical period:** 2022–2025  
**Database:** PostgreSQL 19  
**Database name:** agriroute_db  
**Primary data format:** Parquet  
**Processing tools:** Python, Pandas, DuckDB  
**Database connectivity:** SQLAlchemy and psycopg2

## 2. Database Architecture

Three separate tables are maintained inside the PostgreSQL database.

| Table Name | Crop | Records |
|---|---|---:|
| onion_prices | Onion | 61,991 |
| tomato_prices | Tomato | 41,620 |
| potato_prices | Potato | 26,940 |
| **Total** | | **130,551** |

Each table contains the same 16-column structure.

## 3. Table Schema

The following columns are present in all three crop tables.

| Column | PostgreSQL Data Type | Description |
|---|---|---|
| source_file | VARCHAR | Original source filename |
| state | VARCHAR | State name |
| district | VARCHAR | District name |
| market | VARCHAR | Mandi market name |
| commodity | VARCHAR | Crop or commodity |
| variety | VARCHAR | Crop variety |
| grade | VARCHAR | Commodity grade |
| arrival_date | DATE | Date of mandi arrival |
| min_price | DOUBLE PRECISION | Minimum recorded price |
| max_price | DOUBLE PRECISION | Maximum recorded price |
| modal_price | DOUBLE PRECISION | Modal mandi price |
| commodity_code | BIGINT | Commodity identifier |
| year | INTEGER | Calendar year |
| price_anomaly_flag | BOOLEAN | Indicates a flagged price anomaly |
| price_anomaly_reason | TEXT | Explanation for anomaly status |
| missing_price_range_flag | BOOLEAN | Indicates missing price-range information |

## 4. Database Indexes

Six indexes were created to improve filtering and retrieval performance.

| Index Name | Table | Indexed Column |
|---|---|---|
| idx_onion_date | onion_prices | arrival_date |
| idx_onion_district | onion_prices | district |
| idx_tomato_date | tomato_prices | arrival_date |
| idx_tomato_district | tomato_prices | district |
| idx_potato_date | potato_prices | arrival_date |
| idx_potato_district | potato_prices | district |

These indexes support queries involving historical dates and district-level filtering.

## 5. Data Loading Process

The cleaned Parquet datasets were imported into PostgreSQL using a Python script.

The loading process involved:

1. Reading the cleaned Parquet files using Pandas.
2. Validating the expected 16 columns.
3. Converting arrival dates into date format.
4. Converting column names to lowercase to match PostgreSQL table names.
5. Establishing a connection using SQLAlchemy and psycopg2.
6. Inserting records into the respective crop tables.
7. Using database transactions to protect against partial imports.

## 6. Data Verification

The imported record counts were verified using SQL queries.

| Crop Table | Expected Records | Verified Records |
|---|---:|---:|
| onion_prices | 61,991 | 61,991 |
| tomato_prices | 41,620 | 41,620 |
| potato_prices | 26,940 | 26,940 |
| **Total** | **130,551** | **130,551** |

The database schema was also checked through PostgreSQL's information_schema.columns view.

A total of 48 columns were verified across the three tables.

## 7. Example SQL Queries

### Total records by crop

```sql
SELECT 'Onion' AS crop, COUNT(*) FROM onion_prices
UNION ALL
SELECT 'Tomato', COUNT(*) FROM tomato_prices
UNION ALL
SELECT 'Potato', COUNT(*) FROM potato_prices;
```

### Average modal price by crop

```sql
SELECT
    'Onion' AS crop,
    ROUND(AVG(modal_price)::numeric, 2) AS average_price
FROM onion_prices

UNION ALL

SELECT
    'Tomato',
    ROUND(AVG(modal_price)::numeric, 2)
FROM tomato_prices

UNION ALL

SELECT
    'Potato',
    ROUND(AVG(modal_price)::numeric, 2)
FROM potato_prices;
```

### District-wise average onion price

```sql
SELECT
    district,
    ROUND(AVG(modal_price)::numeric, 2) AS average_price,
    COUNT(*) AS record_count
FROM onion_prices
GROUP BY district
ORDER BY average_price DESC;
```

## 8. Final Database Status

The PostgreSQL database has been successfully configured.

- Database: agriroute_db
- PostgreSQL version: 19
- Crop tables: 3
- Columns: 16 per table
- Imported records: 130,551
- Performance indexes: 6
- Data period: 2022–2025

The database provides a structured foundation for historical mandi price analysis and future forecasting features in AgriRoute AI.
