
from pathlib import Path
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[2]

GOLD_DATA_DIR = PROJECT_ROOT / "data" / "gold" / "weather_data_gold"


def save_gold_dataset(df, dataset_name):
    """
    Save a Gold DataFrame as a Parquet dataset.
    """

    if df.empty:
        raise ValueError(
            f"Cannot save empty Gold dataset: {dataset_name}"
        )

    dataset_dir = GOLD_DATA_DIR / dataset_name
    dataset_dir.mkdir(parents=True, exist_ok=True)

    output_file = dataset_dir / "part-0.parquet"

    df.to_parquet(
        output_file,
        engine="pyarrow",
        index=False
    )

    return output_file


def save_all_gold_datasets(
    observations_df,
    daily_summary_df,
    city_comparison_df
):
    """
    Persist all three Gold datasets.
    """

    saved_files = {}

    saved_files["gold_weather_observations"] = (
        save_gold_dataset(
            observations_df,
            "gold_weather_observations"
        )
    )

    saved_files["gold_city_daily_summary"] = (
        save_gold_dataset(
            daily_summary_df,
            "gold_city_daily_summary"
        )
    )

    saved_files["gold_city_comparison"] = (
        save_gold_dataset(
            city_comparison_df,
            "gold_city_comparison"
        )
    )

    return saved_files
