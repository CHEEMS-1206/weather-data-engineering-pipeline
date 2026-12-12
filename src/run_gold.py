
import pandas as pd

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]

SILVER_DATA_DIR = (
    PROJECT_ROOT
    / "data"
    / "silver"
    / "weather_data_cleaned"
)

from src.gold.gold_transformer import (
    create_gold_weather_observations,
    create_gold_city_daily_summary,
    create_gold_city_comparison
)

from src.gold.gold_writer import save_all_gold_datasets
from src.database.duckdb_manager import create_database


def run_gold_pipeline():

    print("\n========== GOLD PIPELINE STARTED ==========")

    # Always read the complete Silver dataset.
    # The Silver writer may have merged new observations
    # with previously stored observations.
    silver_df = pd.read_parquet(
        SILVER_DATA_DIR,
        engine="pyarrow"
    )

    print(f"Silver records loaded: {len(silver_df)}")

    # Transform
    observations_df = create_gold_weather_observations(
        silver_df
    )

    daily_summary_df = create_gold_city_daily_summary(
        silver_df
    )

    city_comparison_df = create_gold_city_comparison(
        silver_df
    )

    print("\nGold record counts:")
    print("Observations:", len(observations_df))
    print("Daily summary:", len(daily_summary_df))
    print("City comparison:", len(city_comparison_df))

    # Persist Gold datasets
    saved_files = save_all_gold_datasets(
        observations_df,
        daily_summary_df,
        city_comparison_df
    )

    print("\nGold datasets saved:")

    for dataset_name, file_path in saved_files.items():
        print(f"{dataset_name}: {file_path}")

    # Refresh DuckDB tables from the newly generated Gold data.
    create_database()

    print("\n========== GOLD PIPELINE COMPLETED ==========")


if __name__ == "__main__":
    run_gold_pipeline()
