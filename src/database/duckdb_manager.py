
from pathlib import Path
import duckdb


PROJECT_ROOT = Path(__file__).resolve().parents[2]

GOLD_DATA_DIR = PROJECT_ROOT / "data" / "gold" / "weather_data_gold"

DATABASE_DIR = PROJECT_ROOT / "data" / "warehouse"

DATABASE_PATH = DATABASE_DIR / "weather_warehouse.duckdb"


def create_database():

    DATABASE_DIR.mkdir(parents=True, exist_ok=True)

    connection = duckdb.connect(str(DATABASE_PATH))

    datasets = {
        "gold_weather_observations":
            GOLD_DATA_DIR / "gold_weather_observations" / "part-0.parquet",

        "gold_city_daily_summary":
            GOLD_DATA_DIR / "gold_city_daily_summary" / "part-0.parquet",

        "gold_city_comparison":
            GOLD_DATA_DIR / "gold_city_comparison" / "part-0.parquet"
    }

    for table_name, file_path in datasets.items():

        if not file_path.exists():
            raise FileNotFoundError(
                f"Gold dataset not found: {file_path}"
            )

        connection.execute(
            f"""
            CREATE OR REPLACE TABLE {table_name} AS
            SELECT *
            FROM read_parquet('{file_path.as_posix()}')
            """
        )

        print(f"Created table: {table_name}")

    connection.close()

    print("\nDuckDB warehouse created successfully!")
    print(f"Database location: {DATABASE_PATH}")


if __name__ == "__main__":
    create_database()
