
import pandas as pd


def create_gold_weather_observations(silver_df):
    """
    Create the main analytical weather dataset.
    One row represents one city observation.
    """

    df = silver_df.copy()

    df["observation_hour"] = df["observation_time"].dt.hour
    df["observation_month"] = df["observation_time"].dt.month
    df["observation_year"] = df["observation_time"].dt.year

    df["temperature_category"] = pd.cut(
        df["temperature_celsius"],
        bins=[-float("inf"), 10, 20, 30, float("inf")],
        labels=["Cold", "Mild", "Warm", "Hot"],
        right=False
    )

    return df


def create_gold_city_daily_summary(silver_df):
    """
    Aggregate collected observations by city and local date.
    """

    df = silver_df.copy()

    daily_summary = (
        df.groupby(
            ["city", "observation_date"],
            observed=True
        )
        .agg(
            avg_temperature_celsius=(
                "temperature_celsius", "mean"
            ),
            min_temperature_celsius=(
                "temperature_celsius", "min"
            ),
            max_temperature_celsius=(
                "temperature_celsius", "max"
            ),
            avg_humidity_pct=(
                "relative_humidity_pct", "mean"
            ),
            total_precipitation_mm=(
                "precipitation_mm", "sum"
            ),
            avg_wind_speed_kmh=(
                "wind_speed_kmh", "mean"
            ),
            observation_count=(
                "temperature_celsius", "count"
            )
        )
        .reset_index()
    )

    return daily_summary


def create_gold_city_comparison(silver_df):
    """
    Select the latest available observation for each city.
    """

    df = silver_df.copy()

    df = df.sort_values("observation_time_utc")

    latest_observations = (
        df.groupby("city", observed=True)
        .tail(1)
        .reset_index(drop=True)
    )

    comparison_columns = [
        "city",
        "observation_time_utc",
        "temperature_celsius",
        "apparent_temperature_celsius",
        "relative_humidity_pct",
        "precipitation_mm",
        "wind_speed_kmh"
    ]

    return latest_observations[comparison_columns]
