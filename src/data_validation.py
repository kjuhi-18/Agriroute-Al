
from pathlib import Path
import duckdb
import pandas as pd

DATA_DIR = Path("data/raw/mandi_historical")
REPORT_DIR = Path("data/reports")

REPORT_DIR.mkdir(parents=True, exist_ok=True)

files = sorted(DATA_DIR.rglob("*.parquet"))

if not files:
    raise FileNotFoundError("No Parquet files found.")

con = duckdb.connect()
results = []

for file in files:
    print(f"\nValidating: {file.name}")

    query = """
    SELECT
        COUNT(*) AS total_rows,

        MIN(Arrival_Date) AS earliest_date,
        MAX(Arrival_Date) AS latest_date,

        SUM(CASE WHEN State IS NULL OR TRIM(State) = ''
            THEN 1 ELSE 0 END) AS missing_state,

        SUM(CASE WHEN District IS NULL OR TRIM(District) = ''
            THEN 1 ELSE 0 END) AS missing_district,

        SUM(CASE WHEN Market IS NULL OR TRIM(Market) = ''
            THEN 1 ELSE 0 END) AS missing_market,

        SUM(CASE WHEN Commodity IS NULL OR TRIM(Commodity) = ''
            THEN 1 ELSE 0 END) AS missing_commodity,

        SUM(CASE WHEN Variety IS NULL OR TRIM(Variety) = ''
            THEN 1 ELSE 0 END) AS missing_variety,

        SUM(CASE WHEN Grade IS NULL OR TRIM(Grade) = ''
            THEN 1 ELSE 0 END) AS missing_grade,

        SUM(CASE WHEN Arrival_Date IS NULL
            THEN 1 ELSE 0 END) AS missing_arrival_date,

        SUM(CASE WHEN Min_Price IS NULL
            THEN 1 ELSE 0 END) AS missing_min_price,

        SUM(CASE WHEN Max_Price IS NULL
            THEN 1 ELSE 0 END) AS missing_max_price,

        SUM(CASE WHEN Modal_Price IS NULL
            THEN 1 ELSE 0 END) AS missing_modal_price,

        SUM(CASE WHEN Commodity_Code IS NULL
            THEN 1 ELSE 0 END) AS missing_commodity_code,

        SUM(CASE WHEN Min_Price <= 0
            THEN 1 ELSE 0 END) AS nonpositive_min_price,

        SUM(CASE WHEN Max_Price <= 0
            THEN 1 ELSE 0 END) AS nonpositive_max_price,

        SUM(CASE WHEN Modal_Price <= 0
            THEN 1 ELSE 0 END) AS nonpositive_modal_price,

        SUM(CASE WHEN Min_Price > Max_Price
            THEN 1 ELSE 0 END) AS invalid_price_range,

        SUM(CASE WHEN Modal_Price < Min_Price
                  OR Modal_Price > Max_Price
            THEN 1 ELSE 0 END) AS modal_outside_range,

        SUM(CASE WHEN
            (Min_Price IS NOT NULL AND NOT isfinite(Min_Price))
            OR (Max_Price IS NOT NULL AND NOT isfinite(Max_Price))
            OR (Modal_Price IS NOT NULL AND NOT isfinite(Modal_Price))
            THEN 1 ELSE 0 END) AS nonfinite_prices

    FROM read_parquet(?)
    """

    result = con.execute(query, [str(file)]).df()
    result.insert(0, "file", file.name)

    print(result.to_string(index=False))
    results.append(result)

report = pd.concat(results, ignore_index=True)

output_file = REPORT_DIR / "data_quality_report.csv"
report.to_csv(output_file, index=False)

print("\nVALIDATION COMPLETED")
print("Report saved to:", output_file)

con.close()
