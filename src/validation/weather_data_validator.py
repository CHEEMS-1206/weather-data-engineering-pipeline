
from datetime import datetime
import math


REQUIRED_FIELDS = [
    "temperature_2m",
    "relative_humidity_2m",
    "apparent_temperature",
    "precipitation",
    "weather_code",
    "wind_speed_10m"
]


def is_valid_number(value):
    return (
        isinstance(value, (int, float))
        and not isinstance(value, bool)
        and math.isfinite(value)
    )


def validate_weather_data(data):
    errors = []
    
    # 1. Validate response structure
    if not isinstance(data, dict):
        return False, ["API response must be a JSON object"]

    required_root_fields = [
        "latitude",
        "longitude",
        "timezone",
        "current"
    ]

    for field in required_root_fields:
        if field not in data:
            errors.append(f"Missing root field: {field}")

    if errors:
        return False, errors

    current = data["current"]

    if not isinstance(current, dict):
        return False, ["Current weather data must be an object"]

    # 2. Validate required weather fields
    for field in REQUIRED_FIELDS + ["time"]:
        if field not in current:
            errors.append(f"Missing weather field: {field}")

    if errors:
        return False, errors

    # 3. Validate timestamp
    try:
        datetime.fromisoformat(current["time"])
    except (ValueError, TypeError):
        errors.append("Invalid weather timestamp")

    # 4. Validate numeric fields
    numeric_fields = [
        "temperature_2m",
        "relative_humidity_2m",
        "apparent_temperature",
        "precipitation",
        "wind_speed_10m"
    ]

    for field in numeric_fields:
        value = current[field]

        if not is_valid_number(value):
            errors.append(f"{field} must be a valid number")

    # 5. Validate ranges
    if is_valid_number(current["temperature_2m"]):
        if not -90 <= current["temperature_2m"] <= 60:
            errors.append("Temperature outside allowed range")

    if is_valid_number(current["relative_humidity_2m"]):
        if not 0 <= current["relative_humidity_2m"] <= 100:
            errors.append("Humidity must be between 0 and 100")

    if is_valid_number(current["precipitation"]):
        if current["precipitation"] < 0:
            errors.append("Precipitation cannot be negative")

    if is_valid_number(current["wind_speed_10m"]):
        if current["wind_speed_10m"] < 0:
            errors.append("Wind speed cannot be negative")

    # 6. Validate weather code
    weather_code = current["weather_code"]

    if (
        not isinstance(weather_code, int)
        or isinstance(weather_code, bool)
        or weather_code < 0
    ):
        errors.append("Invalid weather code")

    return len(errors) == 0, errors
