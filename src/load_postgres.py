
import pandas as pd
import numpy as np
from pathlib import Path
from getpass import getpass
from sqlalchemy import create_engine, URL, text

# ==================================================
# 1. PROJECT PATHS
# ==================================================

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "processed"

# ==================================================
# 2. POSTGRESQL CONNECTION
# ==================================================

password = getpass("Enter your PostgreSQL password: ")

connection_url = URL.create(
    drivername="postgresql+psycopg2",
    username="postgres",
    password=password,
    host="127.0.0.1",
    port=5432,
    database="agriroute_db"
)

engine = create_engine(connection_url)

# ==================================================
# 3. DATASET MAPPING
# ==================================================

datasets = {
    "onion": "onion_prices",
    "tomato": "tomato_prices",
    "potato": "potato_prices"
}

expected_columns = [
    "source_file",
    "State",
    "District",
    "Market",
    "Commodity",
    "Variety",
    "Grade",
    "Arrival_Date",
    "Min_Price",
    "Max_Price",
    "Modal_Price",
    "Commodity_Code",
    "Year",
    "price_anomaly_flag",
    "price_anomaly_reason",
    "missing_price_range_flag"
]

# ==================================================
# 4. PREPARE DATAFRAME
# ==================================================

def prepare_dataframe(file_path):

    df = pd.read_parquet(file_path)

    # Validate original columns
    if list(df.columns) != expected_columns:
        raise ValueError(
            f"Column mismatch in {file_path.name}\n"
            f"Found: {list(df.columns)}"
        )

    # Convert date column
    df["Arrival_Date"] = pd.to_datetime(
        df["Arrival_Date"],
        errors="coerce"
    ).dt.date

    # Convert missing values
    df = df.astype(object)
    df = df.replace({np.nan: None, pd.NaT: None})

    # PostgreSQL table columns are lowercase
    df.columns = [column.lower() for column in df.columns]

    return df

# ==================================================
# 5. LOAD DATA INTO POSTGRESQL
# ==================================================

try:

    print("\nConnecting to PostgreSQL...")

    with engine.begin() as connection:

        connection.execute(text("SELECT 1"))

        print("Database connection successful!")

        for crop, table_name in datasets.items():

            file_path = DATA_DIR / f"{crop}.parquet"

            if not file_path.exists():
                raise FileNotFoundError(
                    f"File not found: {file_path}"
                )

            print(f"\nLoading {crop.capitalize()} data...")

            df = prepare_dataframe(file_path)

            print("Records:", len(df))

            # Check table exists
            table_exists = connection.execute(
                text("SELECT to_regclass(:name)"),
                {"name": f"public.{table_name}"}
            ).scalar()

            if table_exists is None:
                raise ValueError(
                    f"Table {table_name} does not exist!"
                )

            # Import records
            df.to_sql(
                name=table_name,
                con=connection,
                schema="public",
                if_exists="append",
                index=False,
                chunksize=500,
                method=None
            )

            print(
                f"{crop.capitalize()} data loaded successfully!"
            )

    print("\n" + "=" * 50)
    print("ALL DATASETS LOADED SUCCESSFULLY!")
    print("=" * 50)

except Exception as error:

    print("\nDATABASE LOADING FAILED")
    print("ERROR TYPE:", type(error).__name__)

    if hasattr(error, "orig"):
        print("ACTUAL DATABASE ERROR:", repr(error.orig))
    else:
        print("ACTUAL ERROR:", repr(error))

    print("\nDatabase transaction rolled back.")

finally:
    engine.dispose()
