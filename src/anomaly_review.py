
from pathlib import Path
import duckdb
import pandas as pd

DATA_DIR = Path("data/raw/mandi_historical")
REPORT_DIR = Path("data/reports")

files = sorted(DATA_DIR.rglob("*.parquet"))

con = duckdb.connect()
results = []

for file in files:
    query = """
    SELECT
        ? AS year_file,
        State,
        District,
        Market,
        Commodity,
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

      AND (
          Modal_Price >= 100000
          OR (
              LOWER(TRIM(Commodity)) = 'onion'
              AND LOWER(TRIM(Market)) LIKE '%kalvan%'
              AND Arrival_Date BETWEEN
                  DATE '2024-12-09' AND DATE '2025-01-06'
          )
      )

    ORDER BY Arrival_Date, Modal_Price DESC
    """

    result = con.execute(
        query, [file.name, str(file)]
    ).df()

    if not result.empty:
        results.append(result)

if results:
    report = pd.concat(results, ignore_index=True)

    print("\nANOMALY REVIEW:")
    print(report.to_string(index=False))

    output = REPORT_DIR / "anomaly_review.csv"
    report.to_csv(output, index=False)

    print("\nReport saved to:", output)
else:
    print("No matching records found.")

con.close()
