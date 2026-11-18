import pandas as pd

def transform_weather_data(data, city_name):

    current = data["current"]

    transformed_data = {
        "city": city_name,
        "latitude": data["latitude"],
        "longitude": data["longitude"],
        "timezone": data["timezone"],
        "elevation": data["elevation"],
        "observation_time": current["time"],
        "interval_seconds": current["interval"],
        "temperature_celsius": current["temperature_2m"],
        "relative_humidity_pct": current["relative_humidity_2m"],
        "apparent_temperature_celsius": current["apparent_temperature"],
        "precipitation_mm": current["precipitation"],
        "weather_code": current["weather_code"],
        "wind_speed_kmh": current["wind_speed_10m"]
    }

    return transformed_data

def create_weather_dataframe(records):
    df = pd.DataFrame(records)

    return df