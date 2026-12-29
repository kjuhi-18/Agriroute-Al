
from pathlib import Path
import duckdb

DATA_DIR = Path("data/raw/mandi_historical")

files = sorted(DATA_DIR.rglob("*.parquet"))

if not files:
    raise FileNotFoundError("No Parquet files found!")

con = duckdb.connect()

for file in files:

    print("\n" + "=" * 70)
    print("FILE:", file.name)
    print("=" * 70)

    # Inspect column names and data types
    schema = con.execute(
        "DESCRIBE SELECT * FROM read_parquet(?)",
        [str(file)]
    ).df()

    print("\nSCHEMA:")
    print(schema.to_string(index=False))

    # Display five sample records
    sample = con.execute(
        "SELECT * FROM read_parquet(?) LIMIT 5",
        [str(file)]
    ).df()

    print("\nFIVE SAMPLE RECORDS:")
    print(sample.to_string(index=False))

    # Count total records
    count = con.execute(
        "SELECT COUNT(*) FROM read_parquet(?)",
        [str(file)]
    ).fetchone()[0]

    print("\nTOTAL ROWS:", count)

con.close()

print("\nDATA INSPECTION COMPLETED!")
