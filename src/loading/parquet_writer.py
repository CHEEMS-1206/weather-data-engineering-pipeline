
from pathlib import Path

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
        "city"
    ]

    missing_columns = [
        column for column in required_columns
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing partition columns: {missing_columns}"
        )

    SILVER_DATA_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    df.to_parquet(
        SILVER_DATA_DIR,
        engine="pyarrow",
        partition_cols=["observation_date", "city"],
        index=False
    )

    return SILVER_DATA_DIR
