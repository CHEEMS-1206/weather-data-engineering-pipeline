from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

SILVER_DATA_DIR = (
    PROJECT_ROOT / "data" / "silver" / "weather_data_cleaned"
)


def save_to_parquet(df):

    SILVER_DATA_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    output_file = SILVER_DATA_DIR / "weather_data.parquet"

    df.to_parquet(
        output_file,
        engine="pyarrow",
        index=False
    )

    return output_file