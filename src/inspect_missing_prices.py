
from pathlib import Path
import duckdb
import pandas as pd

DATA_DIR = Path("data/raw/mandi_historical")
REPORT_DIR = Path("data/reports")

REPORT_DIR.mkdir(parents=True, exist_ok=True)

files = sorted(DATA_DIR.rglob("*.parquet"))
con = duckdb.connect()

results = []

for file in files:
    query = """
    SELECT
        ? AS year_file,
        Commodity,
        COUNT(*) AS total_records,

        SUM(CASE WHEN Min_Price IS NULL
            THEN 1 ELSE 0 END) AS missing_min,

        SUM(CASE WHEN Max_Price IS NULL
            THEN 1 ELSE 0 END) AS missing_max,

        SUM(CASE WHEN Min_Price IS NULL
                  AND Max_Price IS NULL
            THEN 1 ELSE 0 END) AS both_missing,

        SUM(CASE WHEN Min_Price IS NULL
                  OR Max_Price IS NULL
            THEN 1 ELSE 0 END) AS either_missing

    FROM read_parquet(?)

    WHERE LOWER(TRIM(State)) = 'maharashtra'
      AND LOWER(TRIM(Commodity)) IN
          ('onion', 'tomato', 'potato')

    GROUP BY Commodity
    ORDER BY Commodity
    """

    result = con.execute(
        query, [file.name, str(file)]
    ).df()

    results.append(result)

report = pd.concat(results, ignore_index=True)

output = REPORT_DIR / "maharashtra_missing_prices.csv"
report.to_csv(output, index=False)

print(report.to_string(index=False))
print("\nReport saved to:", output)

con.close()
