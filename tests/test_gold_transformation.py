
import pandas as pd
import pytest

from src.gold.gold_transformer import (
    create_gold_weather_observations,
    create_gold_city_daily_summary,
    create_gold_city_comparison
)


@pytest.fixture
def sample_silver_data():

    return pd.DataFrame([
        {
            "city": "Delhi",
            "latitude": 28.61,
            "longitude": 77.20,
            "timezone": "Asia/Kolkata",
            "elevation": 216.0,
            "observation_time": pd.Timestamp("2026-12-12 10:00:00"),
            "observation_time_utc": pd.Timestamp("2026-12-12 04:30:00", tz="UTC"),
            "interval_seconds": 900,
            "temperature_celsius": 15.0,
            "relative_humidity_pct": 50,
            "apparent_temperature_celsius": 14.0,
            "precipitation_mm": 0.0,
            "weather_code": 1,
            "wind_speed_kmh": 10.0,
            "observation_date": "2026-12-12"
        },
        {
            "city": "Delhi",
            "latitude": 28.61,
            "longitude": 77.20,
            "timezone": "Asia/Kolkata",
            "elevation": 216.0,
            "observation_time": pd.Timestamp("2026-12-12 11:00:00"),
            "observation_time_utc": pd.Timestamp("2026-12-12 05:30:00", tz="UTC"),
            "interval_seconds": 900,
            "temperature_celsius": 25.0,
            "relative_humidity_pct": 60,
            "apparent_temperature_celsius": 24.0,
            "precipitation_mm": 1.0,
            "weather_code": 2,
            "wind_speed_kmh": 12.0,
            "observation_date": "2026-12-12"
        },
        {
            "city": "Mumbai",
            "latitude": 19.07,
            "longitude": 72.87,
            "timezone": "Asia/Kolkata",
            "elevation": 10.0,
            "observation_time": pd.Timestamp("2026-12-12 11:00:00"),
            "observation_time_utc": pd.Timestamp("2026-12-12 05:30:00", tz="UTC"),
            "interval_seconds": 900,
            "temperature_celsius": 32.0,
            "relative_humidity_pct": 70,
            "apparent_temperature_celsius": 35.0,
            "precipitation_mm": 2.0,
            "weather_code": 3,
            "wind_speed_kmh": 15.0,
            "observation_date": "2026-12-12"
        }
    ])


# ---------------------------------------------
# TEST 1: GOLD WEATHER OBSERVATIONS
# ---------------------------------------------

def test_gold_weather_observations(sample_silver_data):

    result = create_gold_weather_observations(
        sample_silver_data
    )

    assert len(result) == 3

    assert "observation_hour" in result.columns
    assert "observation_month" in result.columns
    assert "observation_year" in result.columns
    assert "temperature_category" in result.columns

    assert result["temperature_category"].astype(str).tolist() == [
        "Mild",
        "Warm",
        "Hot"
    ]

    assert result["observation_month"].tolist() == [12, 12, 12]
    assert result["observation_year"].tolist() == [2026, 2026, 2026]


# ---------------------------------------------
# TEST 2: DAILY SUMMARY AGGREGATIONS
# ---------------------------------------------

def test_gold_daily_summary(sample_silver_data):

    result = create_gold_city_daily_summary(
        sample_silver_data
    )

    assert len(result) == 2

    delhi = result[result["city"] == "Delhi"].iloc[0]

    assert delhi["avg_temperature_celsius"] == 20.0
    assert delhi["min_temperature_celsius"] == 15.0
    assert delhi["max_temperature_celsius"] == 25.0
    assert delhi["avg_humidity_pct"] == 55.0
    assert delhi["total_precipitation_mm"] == 1.0
    assert delhi["avg_wind_speed_kmh"] == 11.0
    assert delhi["observation_count"] == 2


# ---------------------------------------------
# TEST 3: LATEST CITY OBSERVATIONS
# ---------------------------------------------

def test_gold_city_comparison(sample_silver_data):

    result = create_gold_city_comparison(
        sample_silver_data
    )

    assert len(result) == 2

    delhi = result[result["city"] == "Delhi"].iloc[0]
    mumbai = result[result["city"] == "Mumbai"].iloc[0]

    assert delhi["temperature_celsius"] == 25.0
    assert mumbai["temperature_celsius"] == 32.0

    assert delhi["observation_time_utc"] == pd.Timestamp(
        "2026-12-12 05:30:00",
        tz="UTC"
    )


# ---------------------------------------------
# TEST 4: INPUT DATA MUST NOT BE MODIFIED
# ---------------------------------------------

def test_gold_transformations_do_not_modify_input(
    sample_silver_data
):

    original_df = sample_silver_data.copy(deep=True)

    create_gold_weather_observations(sample_silver_data)
    create_gold_city_daily_summary(sample_silver_data)
    create_gold_city_comparison(sample_silver_data)

    pd.testing.assert_frame_equal(
        sample_silver_data,
        original_df
    )
