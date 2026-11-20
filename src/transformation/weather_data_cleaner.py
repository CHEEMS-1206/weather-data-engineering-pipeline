
import pandas as pd


def clean_weather_dataframe(df):

    df = df.copy()

    # STEP 1: Convert observation time into datetime
    df["observation_time"] = pd.to_datetime(
        df["observation_time"],
        errors="coerce"
    )

    # STEP 2: Remove records missing essential fields
    df = df.dropna(
        subset=["city", "timezone", "observation_time"]
    )

    # STEP 3: Generate a consistent UTC timestamp
    df["observation_time_utc"] = pd.Series(
        pd.NaT,
        index=df.index,
        dtype="datetime64[ns, UTC]"
    )

    # Process timestamps according to each city's timezone
    for timezone_name, group in df.groupby("timezone"):

        try:
            localized_time = group["observation_time"].dt.tz_localize(
                timezone_name,
                ambiguous="NaT",
                nonexistent="NaT"
            )

            df.loc[group.index, "observation_time_utc"] = (
                localized_time.dt.tz_convert("UTC")
            )

        except (KeyError, ValueError, TypeError):
            continue

    # Remove records with invalid timezone conversions
    df = df.dropna(subset=["observation_time_utc"])

    # STEP 4: Generate local observation date
    df["observation_date"] = (
        df["observation_time"].dt.strftime("%Y-%m-%d")
    )

    # STEP 5: Convert numeric columns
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

    # STEP 6: Convert integer columns
    df["interval_seconds"] = pd.to_numeric(
        df["interval_seconds"],
        errors="coerce"
    ).astype("Int64")

    df["weather_code"] = pd.to_numeric(
        df["weather_code"],
        errors="coerce"
    ).astype("Int64")

    # STEP 7: Remove duplicate observations within this batch
    df = df.drop_duplicates(
        subset=["city", "observation_time_utc"],
        keep="last"
    )

    # STEP 8: Reset DataFrame index
    df = df.reset_index(drop=True)

    return df
