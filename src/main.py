
from config.cities import CITIES
from src.extraction.weather_data_extractor import fetch_weather
from src.extraction.save_raw_data import save_raw_data


def main():

    for city in CITIES:

        city_name = city["city"]

        try:
            print(f"Fetching weather data for {city_name}...")

            weather_data = fetch_weather(city)

            file_path = save_raw_data(
                city_name,
                weather_data
            )

            print(f"Successfully saved: {file_path}")

        except Exception as error:
            print(f"Failed for {city_name}: {error}")


if __name__ == "__main__":
    main()
