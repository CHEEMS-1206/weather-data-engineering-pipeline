from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

SILVER_DATA_DIR = (
    PROJECT_ROOT / "data" / "silver" / "weather_data_cleaned"
)


def save_to_parquet(df):

    output_dir = Path("data/silver/weather_data_cleaned")
    output_dir.mkdir(parents=True, exist_ok=True)

    df.to_parquet(
        output_dir,
        engine="pyarrow",
        partition_cols=["observation_date", "city"],
        index=False
    )

    return output_dir