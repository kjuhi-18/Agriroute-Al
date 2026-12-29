
from pathlib import Path
import duckdb

DATA_DIR = Path("data/processed")

con = duckdb.connect()

print("=" * 60)
print("AGRIRoute AI - PROCESSED DATA VERIFICATION")
print("=" * 60)

expected_crops = {
    "onion": 61991,
    "tomato": 41620,
    "potato": 26940
}

for crop, expected_count in expected_crops.items():

    file = DATA_DIR / f"{crop}.parquet"

    print(f"\nChecking: {crop.title()}")

    if not file.exists():
        print("ERROR: File not found!")
        continue

    result = con.execute(
        """
        SELECT
            COUNT(*) AS total_records,
            COUNT(DISTINCT Year) AS unique_years,
            MIN(Year) AS first_year,
            MAX(Year) AS last_year,
            SUM(CASE WHEN price_anomaly_flag
                THEN 1 ELSE 0 END) AS flagged_anomalies
        FROM read_parquet(?)
        """,
        [str(file)]
    ).fetchone()

    print("Total records:", result[0])
    print("Expected records:", expected_count)
    print("Count matches:", result[0] == expected_count)
    print("Unique years:", result[1])
    print("Year range:", result[2], "-", result[3])
    print("Flagged anomalies:", result[4])

# Check the suspicious Kalvan record
print("\n" + "=" * 60)
print("CHECKING KALVAN ONION ANOMALY")
print("=" * 60)

onion_file = DATA_DIR / "onion.parquet"

anomaly = con.execute(
    """
    SELECT
        State,
        District,
        Market,
        Commodity,
        Variety,
        Arrival_Date,
        Min_Price,
        Max_Price,
        Modal_Price,
        price_anomaly_flag,
        price_anomaly_reason

    FROM read_parquet(?)

    WHERE LOWER(TRIM(Market)) = 'kalvan'
      AND Arrival_Date = DATE '2024-12-23'
      AND Commodity = 'Onion'
    """,
    [str(onion_file)]
).df()

if anomaly.empty:
    print("ERROR: Kalvan anomaly not found!")
else:
    print(anomaly.to_string(index=False))

con.close()

print("\n" + "=" * 60)
print("VERIFICATION COMPLETED")
print("=" * 60)
