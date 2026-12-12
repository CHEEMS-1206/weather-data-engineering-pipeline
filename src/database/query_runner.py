
from pathlib import Path
import duckdb


PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATABASE_PATH = (
    PROJECT_ROOT / "data" / "warehouse" / "weather_warehouse.duckdb"
)


def execute_query(query):

    connection = duckdb.connect(str(DATABASE_PATH))

    try:
        result = connection.execute(query).df()
        return result

    finally:
        connection.close()


if __name__ == "__main__":

    query = """
        SELECT
            city,
            temperature_celsius,
            observation_time_utc
        FROM gold_city_comparison
        ORDER BY temperature_celsius DESC;
    """

    result = execute_query(query)

    print(result.to_string(index=False))
