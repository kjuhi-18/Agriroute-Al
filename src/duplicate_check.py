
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

    print("\n" + "=" * 60)
    print("CHECKING:", file.name)
    print("=" * 60)

    path = str(file).replace("\\", "/")

    # Count total and distinct complete records
    exact_query = f"""
    SELECT
        COUNT(*) AS total_rows,
        COUNT(DISTINCT (
            State, District, Market, Commodity,
            Variety, Grade, Arrival_Date,
            Min_Price, Max_Price, Modal_Price,
            Commodity_Code
        )) AS unique_rows
    FROM read_parquet('{path}')
    """

    exact = con.execute(exact_query).df()

    exact_extra = (
        int(exact.iloc[0]["total_rows"])
        - int(exact.iloc[0]["unique_rows"])
    )

    # Check repeated market observations
    business_query = f"""
    SELECT
        COUNT(*) AS duplicate_groups,
        COALESCE(SUM(cnt - 1), 0) AS extra_rows
    FROM (
        SELECT COUNT(*) AS cnt
        FROM read_parquet('{path}')
        GROUP BY
            State, District, Market, Commodity,
            Variety, Grade, Arrival_Date, Commodity_Code
        HAVING COUNT(*) > 1
    )
    """

    business = con.execute(business_query).df()

    print("\nEXACT DUPLICATE RESULTS:")
    print("Total rows:", int(exact.iloc[0]["total_rows"]))
    print("Unique rows:", int(exact.iloc[0]["unique_rows"]))
    print("Exact duplicate extra rows:", exact_extra)

    print("\nBUSINESS-KEY DUPLICATE RESULTS:")
    print(business.to_string(index=False))

    results.append({
        "file": file.name,
        "total_rows": int(exact.iloc[0]["total_rows"]),
        "unique_rows": int(exact.iloc[0]["unique_rows"]),
        "exact_duplicate_extra_rows": exact_extra,
        "business_duplicate_groups": int(
            business.iloc[0]["duplicate_groups"]
        ),
        "business_duplicate_extra_rows": int(
            business.iloc[0]["extra_rows"]
        )
    })

report = pd.DataFrame(results)

report.to_csv(
    REPORT_DIR / "duplicate_report.csv",
    index=False
)

print("\n" + "=" * 60)
print("CORRECTED DUPLICATE CHECK COMPLETED")
print("=" * 60)

print(report.to_string(index=False))

con.close()
