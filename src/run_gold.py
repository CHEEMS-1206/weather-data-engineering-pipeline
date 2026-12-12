
import pandas as pd

from src.gold.gold_transformer import (
    create_gold_weather_observations,
    create_gold_city_daily_summary,
    create_gold_city_comparison
)

from src.gold.gold_writer import save_all_gold_datasets


def main():

    print("Reading Silver data...")

    silver_df = pd.read_parquet(
        "data/silver/weather_data_cleaned",
        engine="pyarrow"
    )

    print(f"Silver records loaded: {len(silver_df)}")

    print("\nTransforming Gold datasets...")

    observations_df = create_gold_weather_observations(
        silver_df
    )

    daily_summary_df = create_gold_city_daily_summary(
        silver_df
    )

    city_comparison_df = create_gold_city_comparison(
        silver_df
    )

    print("\nGold dataset record counts:")
    print("Weather observations:", len(observations_df))
    print("Daily summary:", len(daily_summary_df))
    print("City comparison:", len(city_comparison_df))

    print("\nSaving Gold datasets...")

    saved_files = save_all_gold_datasets(
        observations_df,
        daily_summary_df,
        city_comparison_df
    )

    for dataset_name, file_path in saved_files.items():
        print(f"{dataset_name}: {file_path}")

    print("\nGold layer execution completed!")


if __name__ == "__main__":
    main()
