
import pandas as pd
import pytest

import src.main as pipeline
import src.loading.parquet_writer as parquet_writer


def make_valid_weather_response(city_index=0):
    """Create a realistic Open-Meteo response for testing."""

    return {
        "latitude": 28.6139,
        "longitude": 77.2090,
        "timezone": "Asia/Kolkata",
        "elevation": 216.0,
        "current": {
            "time": "2026-11-20T12:00",
            "interval": 900,
            "temperature_2m": 25.5 + city_index,
            "relative_humidity_2m": 60,
            "apparent_temperature": 26.0,
            "precipitation": 0.0,
            "weather_code": 1,
            "wind_speed_10m": 10.5
        }
    }


def make_silver_dataframe(city="Delhi", timestamp="2026-11-20T06:30:00+00:00"):
    """Create a small DataFrame for Silver writer tests."""

    return pd.DataFrame([{
        "city": city,
        "latitude": 28.6139,
        "longitude": 77.2090,
        "timezone": "Asia/Kolkata",
        "elevation": 216.0,
        "observation_time": pd.Timestamp("2026-11-20 12:00:00"),
        "observation_time_utc": pd.Timestamp(timestamp),
        "interval_seconds": 900,
        "temperature_celsius": 25.5,
        "relative_humidity_pct": 60,
        "apparent_temperature_celsius": 26.0,
        "precipitation_mm": 0.0,
        "weather_code": 1,
        "wind_speed_kmh": 10.5,
        "observation_date": "2026-11-20"
    }])


# --------------------------------------------------
# TEST 1: REPEATED EXECUTION DOES NOT CREATE DUPLICATES
# --------------------------------------------------

def test_repeated_execution_does_not_create_duplicates(
    tmp_path,
    monkeypatch
):
    monkeypatch.setattr(
        parquet_writer,
        "SILVER_DATA_DIR",
        tmp_path / "silver"
    )

    df = make_silver_dataframe()

    # First execution
    parquet_writer.save_to_parquet(df)

    # Second execution with the same observation
    parquet_writer.save_to_parquet(df)

    parquet_files = list(
        parquet_writer.SILVER_DATA_DIR.rglob("*.parquet")
    )

    assert len(parquet_files) == 1

    saved_df = pd.read_parquet(parquet_files[0])

    assert len(saved_df) == 1
    assert saved_df["temperature_celsius"].iloc[0] == 25.5


# --------------------------------------------------
# TEST 2: API FAILURE FOR ONE CITY DOES NOT STOP OTHERS
# --------------------------------------------------

def test_api_failure_does_not_stop_remaining_cities(monkeypatch):

    cities = [
        {"city": "Delhi"},
        {"city": "Mumbai"}
    ]

    monkeypatch.setattr(pipeline, "CITIES", cities)

    def mock_fetch_weather(city):
        if city["city"] == "Delhi":
            raise ConnectionError("Simulated API failure")

        return make_valid_weather_response()

    monkeypatch.setattr(
        pipeline,
        "fetch_weather",
        mock_fetch_weather
    )

    monkeypatch.setattr(
        pipeline,
        "save_raw_data",
        lambda city, data: f"{city}.json"
    )

    saved_records = []

    monkeypatch.setattr(
        pipeline,
        "save_to_parquet",
        lambda df: saved_records.append(df.copy()) or "silver"
    )

    pipeline.main()

    # Mumbai should still reach Silver despite Delhi's failure.
    assert len(saved_records) == 1
    assert saved_records[0]["city"].tolist() == ["Mumbai"]


# --------------------------------------------------
# TEST 3: INVALID DATA DOES NOT REACH SILVER
# --------------------------------------------------

def test_invalid_weather_data_does_not_reach_silver(monkeypatch):

    cities = [{"city": "Delhi"}]

    monkeypatch.setattr(pipeline, "CITIES", cities)

    invalid_data = make_valid_weather_response()

    # Humidity above 100% is invalid.
    invalid_data["current"]["relative_humidity_2m"] = 150

    monkeypatch.setattr(
        pipeline,
        "fetch_weather",
        lambda city: invalid_data
    )

    bronze_saved = []

    monkeypatch.setattr(
        pipeline,
        "save_raw_data",
        lambda city, data: bronze_saved.append(city) or "Delhi.json"
    )

    silver_saved = []

    monkeypatch.setattr(
        pipeline,
        "save_to_parquet",
        lambda df: silver_saved.append(df.copy())
    )

    pipeline.main()

    # Raw response should still be saved in Bronze.
    assert bronze_saved == ["Delhi"]

    # Invalid data must not reach Silver.
    assert silver_saved == []


# --------------------------------------------------
# TEST 4: FAILED WRITE PRESERVES EXISTING SILVER DATA
# --------------------------------------------------

def test_failed_write_preserves_existing_partition(
    tmp_path,
    monkeypatch
):

    monkeypatch.setattr(
        parquet_writer,
        "SILVER_DATA_DIR",
        tmp_path / "silver"
    )

    original_df = make_silver_dataframe()

    # Save an original observation.
    parquet_writer.save_to_parquet(original_df)

    partition_dir = next(
        parquet_writer.SILVER_DATA_DIR.rglob("city=*")
    )

    original_file = partition_dir / "part-0.parquet"

    original_saved_df = pd.read_parquet(original_file)

    assert len(original_saved_df) == 1

    # Create a new observation for the same partition.
    new_df = make_silver_dataframe(
        timestamp="2026-11-20T06:45:00+00:00"
    )

    new_df["temperature_celsius"] = 27.0

    # Simulate a failure during temporary-file verification.
    def simulate_verification_failure(*args, **kwargs):
        raise ValueError("Simulated verification failure")

    monkeypatch.setattr(
        parquet_writer,
        "verify_parquet_file",
        simulate_verification_failure
    )

    with pytest.raises(
        ValueError,
        match="Simulated verification failure"
    ):
        parquet_writer.save_to_parquet(new_df)

    # The original partition must still exist and be readable.
    assert original_file.exists()

    final_df = pd.read_parquet(original_file)

    assert len(final_df) == 1
    assert (
        final_df["temperature_celsius"].iloc[0]
        == original_saved_df["temperature_celsius"].iloc[0]
    )
