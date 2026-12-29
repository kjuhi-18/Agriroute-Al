
from pathlib import Path
import duckdb

DATA_DIR = Path("data/raw/mandi_historical")

files = sorted(DATA_DIR.rglob("*.parquet"))

con = duckdb.connect()

schemas = {}

for file in files:

    print("\n" + "=" * 60)
    print("FILE:", file.name)
    print("=" * 60)

    schema = con.execute(
        "DESCRIBE SELECT * FROM read_parquet(?)",
        [str(file)]
    ).df()

    # Store column names and data types
    schemas[file.name] = list(
        zip(schema["column_name"], schema["column_type"])
    )

    print(schema[["column_name", "column_type"]].to_string(index=False))


print("\n" + "=" * 60)
print("SCHEMA COMPARISON")
print("=" * 60)

reference_schema = next(iter(schemas.values()))

for filename, schema in schemas.items():

    if schema == reference_schema:
        print(f"{filename}: MATCH")
    else:
        print(f"{filename}: DIFFERENT")

con.close()
