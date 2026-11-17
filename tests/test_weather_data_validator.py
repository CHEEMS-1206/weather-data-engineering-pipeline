
from src.validation.weather_data_validator import validate_weather_data


def get_sample_data():

    return {
        "latitude": 28.625,
        "longitude": 77.25,
        "timezone": "Asia/Kolkata",
        "current": {
            "time": "2026-11-17T18:00",
            "temperature_2m": 25.0,
            "relative_humidity_2m": 45,
            "apparent_temperature": 26.0,
            "precipitation": 0.0,
            "weather_code": 1,
            "wind_speed_10m": 8.2
        }
    }


def test_valid_weather_data():

    data = get_sample_data()

    is_valid, errors = validate_weather_data(data)

    assert is_valid is True
    assert errors == []


def test_invalid_humidity():

    data = get_sample_data()

    data["current"]["relative_humidity_2m"] = 150

    is_valid, errors = validate_weather_data(data)

    assert is_valid is False
    assert "Humidity must be between 0 and 100" in errors


def test_missing_temperature():

    data = get_sample_data()

    del data["current"]["temperature_2m"]

    is_valid, errors = validate_weather_data(data)

    assert is_valid is False
    assert "Missing weather field: temperature_2m" in errors


def test_invalid_temperature_type():

    data = get_sample_data()

    data["current"]["temperature_2m"] = "twenty-five"

    is_valid, errors = validate_weather_data(data)

    assert is_valid is False
    assert "temperature_2m must be a valid number" in errors
