
import pandas as pd
from pathlib import Path

silver_path = Path("data/silver/weather_data_cleaned")

# Find all Parquet files recursively
parquet_files = list(silver_path.rglob("*.parquet"))

if not parquet_files:
    print("No Parquet files found in Silver layer.")
else:
    # Read all partitioned Parquet files together
    df = pd.read_parquet(
        silver_path,
        engine="pyarrow"
    )

    print("Data:")
    print(df)

    print("\nData types:")
    print(df.dtypes)

    print("\nNumber of records:")
    print(len(df))

    print("\nRecords per city:")
    print(df.groupby("city").size())

    print("\nDuplicate observations:")
    print(
        df.duplicated(
            subset=["city", "observation_time_utc"]
        ).sum()
    )
