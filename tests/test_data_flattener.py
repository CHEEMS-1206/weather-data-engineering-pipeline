from src.transformation.weather_data_transformer import transform_weather_data

test_data = {
    "latitude": 40.710335,
    "longitude": -73.99308,
    "generationtime_ms": 0.2073049545288086,
    "utc_offset_seconds": -18000,
    "timezone": "America/New_York",
    "timezone_abbreviation": "GMT-5",
    "elevation": 32.0,
    "current_units": {
        "time": "iso8601",
        "interval": "seconds",
        "temperature_2m": "\u00b0C",
        "relative_humidity_2m": "%",
        "apparent_temperature": "\u00b0C",
        "precipitation": "mm",
        "weather_code": "wmo code",
        "wind_speed_10m": "km/h"
    },
    "current": {
        "time": "2026-11-18T08:00",
        "interval": 900,
        "temperature_2m": 5.8,
        "relative_humidity_2m": 82,
        "apparent_temperature": 3.3,
        "precipitation": 0.0,
        "weather_code": 0,
        "wind_speed_10m": 6.1
    }
}


def test_transform_weather_data():
    result = transform_weather_data(test_data, "New York")

    assert result["city"] == "New York"
    assert result["temperature_celsius"] == 5.8
    assert result["relative_humidity_pct"] == 82