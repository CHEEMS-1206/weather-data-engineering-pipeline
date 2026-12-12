
import pandas as pd
import duckdb
import pytest

import src.main as pipeline
import src.loading.parquet_writer as parquet_writer
import src.gold.gold_writer as gold_writer
import src.database.duckdb_manager as duckdb_manager
import src.run_gold as gold_pipeline


def make_weather_response(city_index):
    return {
        "latitude": 28.6139,
        "longitude": 77.2090,
        "timezone": "Asia/Kolkata",
        "elevation": 216.0,
        "current": {
            "time": "2026-12-12T10:30",
            "interval": 900,
            "temperature_2m": 20.0 + city_index,
            "relative_humidity_2m": 60,
            "apparent_temperature": 21.0 + city_index,
            "precipitation": 0.0,
            "weather_code": 1,
            "wind_speed_10m": 10.0
        }
    }


def test_complete_pipeline_end_to_end(
    tmp_path,
    monkeypatch
):
    # ------------------------------------------------
    # 1. ISOLATE ALL STORAGE LOCATIONS
    # ------------------------------------------------

    silver_dir = tmp_path / "silver"
    bronze_dir = tmp_path / "bronze"
    gold_dir = tmp_path / "gold"
    warehouse_dir = tmp_path / "warehouse"

    # Make Gold read the temporary Silver dataset.
    monkeypatch.setattr(
        gold_pipeline,
        "SILVER_DATA_DIR",
        silver_dir
    )

    # Prevent main() from invoking Gold automatically.
    # We will invoke Gold explicitly below.
    monkeypatch.setattr(
        pipeline,
        "run_gold_pipeline",
        lambda: None
    )

    monkeypatch.setattr(
        parquet_writer,
        "SILVER_DATA_DIR",
        silver_dir
    )

    monkeypatch.setattr(
        gold_writer,
        "GOLD_DATA_DIR",
        gold_dir
    )

    monkeypatch.setattr(
        duckdb_manager,
        "GOLD_DATA_DIR",
        gold_dir 
    )

    monkeypatch.setattr(
        duckdb_manager,
        "DATABASE_DIR",
        warehouse_dir
    )

    monkeypatch.setattr(
        duckdb_manager,
        "DATABASE_PATH",
        warehouse_dir / "test.duckdb"
    )

    # ------------------------------------------------
    # 2. MOCK API EXTRACTION
    # ------------------------------------------------

    cities = [
        {"city": "Delhi"},
        {"city": "Mumbai"},
        {"city": "London"},
        {"city": "New York"},
        {"city": "Bengaluru"}
    ]

    monkeypatch.setattr(
        pipeline,
        "CITIES",
        cities
    )

    city_data = {
        city["city"]: make_weather_response(index)
        for index, city in enumerate(cities)
    }

    monkeypatch.setattr(
        pipeline,
        "fetch_weather",
        lambda city: city_data[city["city"]]
    )

    # Save Bronze files into the temporary test directory.
    def mock_save_raw_data(city_name, data):
        bronze_dir.mkdir(parents=True, exist_ok=True)

        output_file = bronze_dir / f"{city_name}.json"

        import json
        output_file.write_text(
            json.dumps(data),
            encoding="utf-8"
        )

        return output_file

    monkeypatch.setattr(
        pipeline,
        "save_raw_data",
        mock_save_raw_data
    )

    # ------------------------------------------------
    # 3. RUN EXTRACTION THROUGH SILVER
    # ------------------------------------------------

    pipeline.main()

    assert len(list(bronze_dir.glob("*.json"))) == 5

    silver_files = list(silver_dir.rglob("*.parquet"))

    assert len(silver_files) == 5

    silver_df = pd.read_parquet(
        silver_dir,
        engine="pyarrow"
    )

    assert len(silver_df) == 5
    assert silver_df["city"].nunique() == 5

    # ------------------------------------------------
    # 4. RUN GOLD AND DUCKDB PROCESSING
    # ------------------------------------------------

    gold_pipeline.run_gold_pipeline()

    # Verify all three Gold datasets.
    expected_datasets = [
        "gold_weather_observations",
        "gold_city_daily_summary",
        "gold_city_comparison"
    ]

    for dataset_name in expected_datasets:
        parquet_file = (
            gold_dir / dataset_name / "part-0.parquet"
        )

        assert parquet_file.exists()

    # ------------------------------------------------
    # 5. QUERY DUCKDB
    # ------------------------------------------------

    connection = duckdb.connect(
        str(warehouse_dir / "test.duckdb"),
        read_only=True
    )

    try:
        observations = connection.execute("""
            SELECT *
            FROM gold_weather_observations
        """).fetchdf()

        comparison = connection.execute("""
            SELECT *
            FROM gold_city_comparison
        """).fetchdf()

        assert len(observations) == 5
        assert len(comparison) == 5

        hottest_city = connection.execute("""
            SELECT city, temperature_celsius
            FROM gold_city_comparison
            ORDER BY temperature_celsius DESC
            LIMIT 1
        """).fetchone()

        assert hottest_city[0] == "Bengaluru"
        assert hottest_city[1] == 24.0

    finally:
        connection.close()
