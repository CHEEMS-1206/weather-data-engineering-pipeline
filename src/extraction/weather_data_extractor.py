
import requests

BASE_URL = "https://api.open-meteo.com/v1/forecast"

WEATHER_PARAMETERS = [
    "temperature_2m",
    "relative_humidity_2m",
    "apparent_temperature",
    "precipitation",
    "weather_code",
    "wind_speed_10m"
]


def fetch_weather(city):
    params = {
        "latitude": city["latitude"],
        "longitude": city["longitude"],
        "current": ",".join(WEATHER_PARAMETERS),
        "timezone": "auto"
    }

    response = requests.get(
        BASE_URL,
        params=params,
        timeout=30
    )

    response.raise_for_status()

    return response.json()
