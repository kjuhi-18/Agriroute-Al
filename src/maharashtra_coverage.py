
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
    query = """
    SELECT
        Commodity,
        COUNT(*) AS total_records,
        COUNT(DISTINCT Market) AS unique_markets,
        COUNT(DISTINCT District) AS unique_districts,
        MIN(Arrival_Date) AS earliest_date,
        MAX(Arrival_Date) AS latest_date,
        MIN(Modal_Price) AS minimum_modal_price,
        MAX(Modal_Price) AS maximum_modal_price,
        AVG(Modal_Price) AS average_modal_price

    FROM read_parquet(?)

    WHERE LOWER(TRIM(State)) = 'maharashtra'
      AND LOWER(TRIM(Commodity)) IN
          ('onion', 'tomato', 'potato')

    GROUP BY Commodity
    ORDER BY Commodity
    """

    result = con.execute(query, [str(file)]).df()
    result.insert(0, "year_file", file.name)

    print(f"\n{file.name}")
    print(result.to_string(index=False))

    results.append(result)

report = pd.concat(results, ignore_index=True)

output = REPORT_DIR / "maharashtra_crop_coverage.csv"
report.to_csv(output, index=False)

print("\nCorrected coverage report saved to:", output)

con.close()
