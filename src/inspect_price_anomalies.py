
from pathlib import Path
import duckdb
import pandas as pd

DATA_DIR = Path("data/raw/mandi_historical")
REPORT_DIR = Path("data/reports")
REPORT_DIR.mkdir(parents=True, exist_ok=True)

files = sorted(DATA_DIR.rglob("*.parquet"))

con = duckdb.connect()

summary_results = []
top_results = []

for file in files:

    print("\n" + "=" * 70)
    print("PRICE ANOMALY INSPECTION:", file.name)
    print("=" * 70)

    query = """
    SELECT
        Commodity,
        COUNT(*) AS records,
        MIN(Modal_Price) AS minimum_price,
        APPROX_QUANTILE(Modal_Price, 0.50) AS median_price,
        APPROX_QUANTILE(Modal_Price, 0.99) AS p99_price,
        AVG(Modal_Price) AS average_price,
        MAX(Modal_Price) AS maximum_price

    FROM read_parquet(?)

    WHERE LOWER(TRIM(State)) = 'maharashtra'
      AND LOWER(TRIM(Commodity)) IN
          ('onion', 'tomato', 'potato')
      AND Modal_Price IS NOT NULL

    GROUP BY Commodity
    ORDER BY Commodity
    """

    summary = con.execute(query, [str(file)]).df()
    summary.insert(0, "year_file", file.name)

    print("\nPRICE SUMMARY:")
    print(summary.to_string(index=False))

    summary_results.append(summary)

    # Find the ten highest reported prices per crop
    top_query = """
    SELECT
        Commodity,
        District,
        Market,
        Variety,
        Grade,
        Arrival_Date,
        Min_Price,
        Max_Price,
        Modal_Price,
        Commodity_Code

    FROM read_parquet(?)

    WHERE LOWER(TRIM(State)) = 'maharashtra'
      AND LOWER(TRIM(Commodity)) IN
          ('onion', 'tomato', 'potato')
      AND Modal_Price IS NOT NULL

    QUALIFY ROW_NUMBER() OVER (
        PARTITION BY Commodity
        ORDER BY Modal_Price DESC
    ) <= 10

    ORDER BY Commodity, Modal_Price DESC
    """

    top = con.execute(top_query, [str(file)]).df()
    top.insert(0, "year_file", file.name)

    print("\nTOP 10 HIGHEST PRICES:")
    print(top.to_string(index=False))

    top_results.append(top)

# Save reports
pd.concat(summary_results, ignore_index=True).to_csv(
    REPORT_DIR / "target_crop_price_summary.csv",
    index=False
)

pd.concat(top_results, ignore_index=True).to_csv(
    REPORT_DIR / "target_crop_highest_prices.csv",
    index=False
)

print("\nPRICE ANOMALY INSPECTION COMPLETED")
print("Reports saved in data/reports/")

con.close()
