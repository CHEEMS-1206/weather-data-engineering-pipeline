import json
from pathlib import Path

from src.transformation.weather_data_transformer import (
    transform_weather_data,
    create_weather_dataframe
)

from src.transformation.weather_data_cleaner import (
    clean_weather_dataframe
)

from src.transformation.parquet_writer import save_to_parquet

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DATA_DIR = PROJECT_ROOT / "data" / "bronze" / "weather_data_raw"


def test_weather_transformation():

    records = []

    for file_path in RAW_DATA_DIR.glob("*.json"):

        with open(file_path, "r", encoding="utf-8") as file:
            data = json.load(file)

        city_name = file_path.stem.split("_")[0]

        transformed_record = transform_weather_data(
            data,
            city_name
        )

        records.append(transformed_record)

    df = create_weather_dataframe(records)

    df = clean_weather_dataframe(df)

    output_file = save_to_parquet(df)

    print(df)
    print(f"Silver data saved at: {output_file}")

    assert not df.empty
    assert "temperature_celsius" in df.columns
    assert "observation_time" in df.columns
    assert output_file.exists()