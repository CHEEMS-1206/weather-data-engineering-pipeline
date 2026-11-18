import pandas as pd

file_path = "data/silver/weather_data_cleaned/weather_data.parquet"

df = pd.read_parquet(
    file_path,
    engine="pyarrow"
)

print("Data:")
print(df)

print("\nData types:")
print(df.dtypes)

print("\nNumber of records:")
print(len(df))