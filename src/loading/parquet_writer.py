
from pathlib import Path
from urllib.parse import quote
import shutil
import uuid

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[2]

SILVER_DATA_DIR = (
    PROJECT_ROOT
    / "data"
    / "silver"
    / "weather_data_cleaned"
)



def verify_parquet_file(
    file_path,
    expected_records,
    city,
    observation_date
):
    # TEMPORARY TEST — simulate verification failure for temp
    # raise ValueError("Simulated verification failure")


    # Read the temporary Parquet file
    verified_df = pd.read_parquet(
        file_path,
        engine="pyarrow"
    )

    # Verify row count
    if len(verified_df) != expected_records:
        raise ValueError(
            "Parquet verification failed: row count mismatch"
        )

    # Restore partition columns for verification
    verified_df["city"] = city
    verified_df["observation_date"] = observation_date

    # Verify required timestamp column
    if "observation_time_utc" not in verified_df.columns:
        raise ValueError(
            "Parquet verification failed: UTC timestamp missing"
        )

    # Verify duplicate observations
    if verified_df.duplicated(
        subset=["city", "observation_time_utc"]
    ).any():
        raise ValueError(
            "Parquet verification failed: duplicate observations found"
        )

    return True
    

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

    for (observation_date, city), new_records in df.groupby(
        ["observation_date", "city"]
    ):

        date_dir = (
            SILVER_DATA_DIR
            / f"observation_date={observation_date}"
        )

        partition_dir = (
            date_dir
            / f"city={quote(str(city), safe='')}"
        )

        date_dir.mkdir(
            parents=True,
            exist_ok=True
        )

        # Read existing partition
        if partition_dir.exists():

            existing_records = pd.read_parquet(
                partition_dir,
                engine="pyarrow"
            )

            existing_records["observation_date"] = (
                observation_date
            )
            existing_records["city"] = city

        else:
            existing_records = pd.DataFrame()

        # Merge existing and incoming observations
        combined_records = pd.concat(
            [existing_records, new_records],
            ignore_index=True
        )

        combined_records = combined_records.drop_duplicates(
            subset=["city", "observation_time_utc"],
            keep="last"
        )

        records_to_save = combined_records.drop(
            columns=["observation_date", "city"]
        )

        # Create unique temporary and backup directories
        unique_id = uuid.uuid4().hex

        temp_dir = date_dir / (
            f".city={quote(str(city), safe='')}.tmp-{unique_id}"
        )

        backup_dir = date_dir / (
            f".city={quote(str(city), safe='')}.backup-{unique_id}"
        )

        try:
            # STEP 1: Write to temporary directory
            temp_dir.mkdir()

            temp_file = temp_dir / "part-0.parquet"

            records_to_save.to_parquet(
                temp_file,
                engine="pyarrow",
                index=False
            )

            # STEP 2: Verify the written data
            verify_parquet_file(
                temp_file,
                len(records_to_save),
                city,
                observation_date
            )

            # STEP 3: Move existing partition to backup
            if partition_dir.exists():
                partition_dir.rename(backup_dir)

            try:
                # STEP 4: Promote temporary partition
                temp_dir.rename(partition_dir)

            except Exception:
                # Restore backup if promotion fails
                if backup_dir.exists() and not partition_dir.exists():
                    backup_dir.rename(partition_dir)

                raise

            # STEP 5: Remove backup after successful replacement
            if backup_dir.exists():
                shutil.rmtree(backup_dir)

        except Exception:

            # Remove incomplete temporary data
            if temp_dir.exists():
                shutil.rmtree(temp_dir)

            # Restore backup if replacement did not complete
            if backup_dir.exists() and not partition_dir.exists():
                backup_dir.rename(partition_dir)

            raise

    return SILVER_DATA_DIR
