
import pandas as pd
import pytest
import duckdb

import src.gold.gold_writer as gold_writer
import src.database.duckdb_manager as duckdb_manager


@pytest.fixture
def sample_gold_datasets():
    observations = pd.DataFrame([
        {
            "city": "Delhi",
            "temperature_celsius": 25.0
        },
        {
            "city": "Mumbai",
            "temperature_celsius": 32.0
        }
    ])

    daily_summary = pd.DataFrame([
        {
            "city": "Delhi",
            "observation_date": "2026-12-12",
            "avg_temperature_celsius": 25.0
        }
    ])

    city_comparison = pd.DataFrame([
        {
            "city": "Delhi",
            "temperature_celsius": 25.0
        },
        {
            "city": "Mumbai",
            "temperature_celsius": 32.0
        }
    ])

    return observations, daily_summary, city_comparison


# --------------------------------------------------
# TEST 1: SAVE ALL GOLD DATASETS
# --------------------------------------------------

def test_save_all_gold_datasets(
    tmp_path,
    monkeypatch,
    sample_gold_datasets
):
    monkeypatch.setattr(
        gold_writer,
        "GOLD_DATA_DIR",
        tmp_path / "gold"
    )

    observations, daily, comparison = sample_gold_datasets

    saved_files = gold_writer.save_all_gold_datasets(
        observations,
        daily,
        comparison
    )

    assert len(saved_files) == 3

    for dataset_name, file_path in saved_files.items():
        assert file_path.exists()
        assert file_path.name == "part-0.parquet"

        saved_df = pd.read_parquet(file_path)

        assert not saved_df.empty


# --------------------------------------------------
# TEST 2: SAVED DATA MUST MATCH ORIGINAL DATA
# --------------------------------------------------

def test_saved_gold_data_matches_original(
    tmp_path,
    monkeypatch,
    sample_gold_datasets
):
    monkeypatch.setattr(
        gold_writer,
        "GOLD_DATA_DIR",
        tmp_path / "gold"
    )

    observations, daily, comparison = sample_gold_datasets

    saved_files = gold_writer.save_all_gold_datasets(
        observations,
        daily,
        comparison
    )

    loaded_observations = pd.read_parquet(
        saved_files["gold_weather_observations"]
    )

    pd.testing.assert_frame_equal(
        loaded_observations,
        observations
    )


# --------------------------------------------------
# TEST 3: EMPTY DATASET MUST BE REJECTED
# --------------------------------------------------

def test_empty_gold_dataset_is_rejected(
    tmp_path,
    monkeypatch
):
    monkeypatch.setattr(
        gold_writer,
        "GOLD_DATA_DIR",
        tmp_path / "gold"
    )

    with pytest.raises(
        ValueError,
        match="Cannot save empty Gold dataset"
    ):
        gold_writer.save_gold_dataset(
            pd.DataFrame(),
            "empty_dataset"
        )


# --------------------------------------------------
# TEST 4: DUCKDB TABLE CREATION
# --------------------------------------------------

def test_duckdb_creates_all_gold_tables(
    tmp_path,
    monkeypatch,
    sample_gold_datasets
):
    gold_dir = tmp_path / "gold"

    monkeypatch.setattr(
        gold_writer,
        "GOLD_DATA_DIR",
        gold_dir
    )

    observations, daily, comparison = sample_gold_datasets

    gold_writer.save_all_gold_datasets(
        observations,
        daily,
        comparison
    )

    monkeypatch.setattr(
        duckdb_manager,
        "GOLD_DATA_DIR",
        gold_dir
    )

    database_dir = tmp_path / "warehouse"

    monkeypatch.setattr(
        duckdb_manager,
        "DATABASE_DIR",
        database_dir
    )

    monkeypatch.setattr(
        duckdb_manager,
        "DATABASE_PATH",
        database_dir / "test.duckdb"
    )

    duckdb_manager.create_database()

    assert duckdb_manager.DATABASE_PATH.exists()

    connection = duckdb.connect(
        str(duckdb_manager.DATABASE_PATH),
        read_only=True
    )

    try:
        tables = connection.execute(
            "SHOW TABLES"
        ).fetchdf()["name"].tolist()

        expected_tables = {
            "gold_weather_observations",
            "gold_city_daily_summary",
            "gold_city_comparison"
        }

        assert expected_tables.issubset(set(tables))

        observation_count = connection.execute(
            "SELECT COUNT(*) FROM gold_weather_observations"
        ).fetchone()[0]

        assert observation_count == 2

    finally:
        connection.close()
