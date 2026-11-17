
from config.cities import CITIES
from config.logging_config import get_logger

from src.extraction.weather_data_extractor import fetch_weather
from src.extraction.save_raw_data import save_raw_data
from src.validation.weather_data_validator import validate_weather_data

logger = get_logger("weather_pipeline")

def main():
    successful = 0
    failed = 0

    for city in CITIES:

        city_name = city["city"]

        try:
            logger.info(f"Fetching weather for {city_name}")

            weather_data = fetch_weather(city)

            file_path = save_raw_data(
                city_name,
                weather_data
            )

            logger.info(f"Raw data saved: {file_path}")
            
            # Validate response
            is_valid, errors = validate_weather_data(
                weather_data
            )

            if is_valid:
                successful += 1
                logger.info(
                    f"{city_name}: Validation successful"
                )

            else:
                failed += 1

                for error in errors:
                    logger.error(
                        f"{city_name}: {error}"
                    )

        except Exception:
            failed += 1
            logger.exception(
                f"Pipeline failed for {city_name}"
            )

    logger.info("Pipeline execution completed")
    logger.info(f"Successful records: {successful}")
    logger.info(f"Failed records: {failed}")


if __name__ == "__main__":
    main()
