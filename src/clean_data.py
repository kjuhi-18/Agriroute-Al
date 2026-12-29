
from pathlib import Path
import duckdb

# --------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------

DATA_DIR = Path("data/raw/mandi_historical")
OUTPUT_DIR = Path("data/processed")

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Target crops
CROPS = ["onion", "tomato", "potato"]

# Find yearly Parquet files
files = sorted(DATA_DIR.rglob("*.parquet"))

if not files:
    raise FileNotFoundError("No raw Parquet files found.")

# Connect to DuckDB
con = duckdb.connect()

print("=" * 60)
print("AGRIRoute AI - DATA CLEANING PIPELINE")
print("=" * 60)


# --------------------------------------------------
# 2. PROCESS EACH TARGET CROP
# --------------------------------------------------

for crop in CROPS:

    print(f"\nProcessing: {crop.title()}")

    queries = []
    parameters = []

    for file in files:

        query = """
        SELECT
            ? AS source_file,

            TRIM(State) AS State,
            TRIM(District) AS District,
            TRIM(Market) AS Market,

            CASE
                WHEN LOWER(TRIM(Commodity)) = 'onion'
                    THEN 'Onion'
                WHEN LOWER(TRIM(Commodity)) = 'tomato'
                    THEN 'Tomato'
                WHEN LOWER(TRIM(Commodity)) = 'potato'
                    THEN 'Potato'
            END AS Commodity,

            TRIM(Variety) AS Variety,
            TRIM(Grade) AS Grade,

            Arrival_Date,
            Min_Price,
            Max_Price,
            Modal_Price,
            Commodity_Code,

            EXTRACT(YEAR FROM Arrival_Date) AS Year,

            CASE
                WHEN Modal_Price >= 100000
                    THEN TRUE
                WHEN Min_Price > Max_Price
                    THEN TRUE
                WHEN Modal_Price < Min_Price
                  OR Modal_Price > Max_Price
                    THEN TRUE
                WHEN Modal_Price <= 0
                    THEN TRUE
                ELSE FALSE
            END AS price_anomaly_flag,

            CASE
                WHEN Modal_Price >= 100000
                    THEN 'Extreme modal price'
                WHEN Min_Price > Max_Price
                    THEN 'Invalid minimum-maximum range'
                WHEN Modal_Price < Min_Price
                  OR Modal_Price > Max_Price
                    THEN 'Modal price outside range'
                WHEN Modal_Price <= 0
                    THEN 'Non-positive modal price'
                ELSE 'No anomaly detected by current rules'
            END AS price_anomaly_reason,

            CASE
                WHEN Min_Price IS NULL
                  OR Max_Price IS NULL
                    THEN TRUE
                ELSE FALSE
            END AS missing_price_range_flag

        FROM read_parquet(?)

        WHERE LOWER(TRIM(State)) = 'maharashtra'
          AND LOWER(TRIM(Commodity)) = ?
        """

        queries.append(query)

        parameters.extend([
            file.name,
            str(file),
            crop
        ])

    # Combine all four yearly files
    combined_query = " UNION ALL ".join(queries)

    # --------------------------------------------------
    # 3. EXPORT CLEANED PARQUET FILE
    # --------------------------------------------------

    output_file = OUTPUT_DIR / f"{crop}.parquet"

    copy_query = f"""
    COPY (
        {combined_query}
    )
    TO '{output_file.as_posix()}'
    (FORMAT PARQUET, COMPRESSION ZSTD)
    """

    con.execute(copy_query, parameters)

    # --------------------------------------------------
    # 4. VERIFY EXPORTED FILE
    # --------------------------------------------------

    summary = con.execute(
        """
        SELECT
            COUNT(*) AS total_records,

            SUM(
                CASE WHEN price_anomaly_flag
                THEN 1 ELSE 0 END
            ) AS flagged_records,

            SUM(
                CASE WHEN missing_price_range_flag
                THEN 1 ELSE 0 END
            ) AS missing_price_range_records,

            MIN(Year) AS first_year,
            MAX(Year) AS last_year

        FROM read_parquet(?)
        """,
        [str(output_file)]
    ).fetchone()

    print("\nSaved:", output_file)
    print("Total records:", summary[0])
    print("Flagged anomalies:", summary[1])
    print("Missing price ranges:", summary[2])
    print("Years:", summary[3], "-", summary[4])


# --------------------------------------------------
# 5. FINISH
# --------------------------------------------------

con.close()

print("\n" + "=" * 60)
print("CLEANING PIPELINE COMPLETED SUCCESSFULLY")
print("=" * 60)
