
# AgriRoute AI – Data Source Documentation

## 1. Dataset Overview

**Dataset:** India Mandi Daily Prices  
**Time Period:** 2022–2025  
**Geographical Focus:** Maharashtra, India  
**Target Crops:** Onion, Tomato and Potato  
**Data Format:** Parquet  

## 2. Data Source

**Primary Source:** AGMARKNET (Agricultural Marketing Information Network)

**Government Data Portal:**
https://data.gov.in/resource/variety-wise-daily-market-prices-data-commodity

**Dataset Repository:**
https://huggingface.co/datasets/DHIVAKARNAIDUSUNKARI/mandi-india-daily-prices-2001-2026

The Hugging Face repository provides the historical dataset used in this project. The Government of India resource is maintained as the official provenance reference.

## 3. Dataset Columns

| Column | Description |
|---|---|
| State | Indian state |
| District | District name |
| Market | Agricultural market name |
| Commodity | Crop or commodity |
| Variety | Crop variety |
| Grade | Product grade |
| Arrival_Date | Date of market observation |
| Min_Price | Minimum wholesale price |
| Max_Price | Maximum wholesale price |
| Modal_Price | Modal wholesale price |
| Commodity_Code | Commodity identifier |

## 4. Price Unit

All three price fields are documented in:

**Indian Rupees per Quintal (₹/quintal).**

1 quintal = 100 kilograms.

## 5. Technology Stack

- Python
- Pandas
- DuckDB
- Parquet
- PostgreSQL
- VS Code

## 6. Data Acquisition

Four yearly Parquet files were downloaded:
- 2022
- 2023
- 2024
- 2025

## 7. Data Quality Findings

- All four yearly files have matching schemas.
- No missing Modal_Price values were found.
- Missing Min_Price and Max_Price values exist in the overall dataset.
- No missing Min_Price or Max_Price values were found in the target Maharashtra crops.
- No non-positive prices were detected in the validation report.
- No invalid Min_Price–Max_Price ranges were detected.
- No exact duplicate rows or selected business-key duplicates were detected.

## 8. Anomaly Investigation

A highly suspicious observation was identified:

- State: Maharashtra
- District: Nashik
- Market: Kalvan
- Commodity: Onion
- Variety: Red
- Date: 23 December 2024
- Min_Price: 917588483
- Max_Price: 917588483
- Modal_Price: 917588483

This observation is flagged for further investigation.

The original raw record must be preserved. It should not be silently deleted or overwritten.

## 9. Data Handling Principles

- Preserve original raw Parquet files.
- Keep raw and processed datasets separate.
- Document all cleaning operations.
- Flag suspicious observations before excluding them.
- Maintain reproducible data-processing scripts.

## 10. Project Objective

To build a reliable agricultural market-price data pipeline for Maharashtra, focusing on Onion, Tomato and Potato, using historical mandi data from 2022–2025.
