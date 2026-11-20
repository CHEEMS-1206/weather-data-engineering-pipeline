
from pathlib import Path
from urllib.parse import quote

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[2]

SILVER_DATA_DIR = (
    PROJECT_ROOT
    / "data"
    / "silver"
    / "weather_data_cleaned"
)


def save_to_parquet(df):

    if df.empty:
        raise ValueError("Cannot save an empty DataFrame to Silver")

    required_columns = [
        "observation_date",
        "city",
        "observation_time_utc"
    ]

    missing_columns = [
        column for column in required_columns
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    SILVER_DATA_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    # Process each affected date and city partition
    for (observation_date, city), new_records in df.groupby(
        ["observation_date", "city"]
    ):

        # Match the Hive-style partition directory structure
        partition_dir = (
            SILVER_DATA_DIR
            / f"observation_date={observation_date}"
            / f"city={quote(str(city), safe='')}"
        )

        partition_dir.mkdir(
            parents=True,
            exist_ok=True
        )

        # Read existing records, if the partition already exists
        existing_files = list(
            partition_dir.glob("*.parquet")
        )

        if existing_files:
            existing_records = pd.read_parquet(
                partition_dir,
                engine="pyarrow"
            )

            # Restore partition columns
            existing_records["observation_date"] = (
                observation_date
            )
            existing_records["city"] = city

        else:
            existing_records = pd.DataFrame()

        # Combine old and new observations
        combined_records = pd.concat(
            [existing_records, new_records],
            ignore_index=True
        )

        # Remove duplicate observations
        combined_records = combined_records.drop_duplicates(
            subset=["city", "observation_time_utc"],
            keep="last"
        )

        # Partition values are represented by directory names
        records_to_save = combined_records.drop(
            columns=["observation_date", "city"]
        )

        # Remove previous Parquet files in this partition
        for file_path in existing_files:
            file_path.unlink()

        # Write the merged partition
        output_file = partition_dir / "part-0.parquet"

        records_to_save.to_parquet(
            output_file,
            engine="pyarrow",
            index=False
        )

    return SILVER_DATA_DIR
