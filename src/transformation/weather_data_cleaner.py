import pandas as pd


def clean_weather_dataframe(df):

    df = df.copy()

    # Convert observation time to datetime
    df["observation_time"] = pd.to_datetime(
        df["observation_time"],
        errors="coerce"
    )

    df["observation_date"] = df["observation_time"].dt.strftime("%Y-%m-%d")

    # Convert numeric columns
    numeric_columns = [
        "latitude",
        "longitude",
        "elevation",
        "temperature_celsius",
        "relative_humidity_pct",
        "apparent_temperature_celsius",
        "precipitation_mm",
        "wind_speed_kmh"
    ]

    for column in numeric_columns:
        df[column] = pd.to_numeric(
            df[column],
            errors="coerce"
        )

    # Convert integer columns
    df["interval_seconds"] = pd.to_numeric(
        df["interval_seconds"],
        errors="coerce"
    ).astype("Int64")

    df["weather_code"] = pd.to_numeric(
        df["weather_code"],
        errors="coerce"
    ).astype("Int64")

    # Remove duplicate observations
    df = df.drop_duplicates(
        subset=["city", "observation_time"]
    )

    return df