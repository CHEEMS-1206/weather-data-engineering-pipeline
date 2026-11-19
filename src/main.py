
from config.cities import CITIES
from config.logging_config import get_logger

from src.extraction.weather_data_extractor import fetch_weather
from src.extraction.save_raw_data import save_raw_data
from src.validation.weather_data_validator import validate_weather_data

from src.transformation.weather_data_transformer import (
    transform_weather_data,
    create_weather_dataframe
)
from src.transformation.weather_data_cleaner import clean_weather_dataframe
from src.transformation.parquet_writer import save_to_parquet

logger = get_logger("weather_pipeline")

def main():

    successful = 0
    failed = 0
    records = []

    # STEP 1: EXTRACT, SAVE BRONZE, VALIDATE AND TRANSFORM

    for city in CITIES:

        city_name = city["city"]

        try:
            logger.info(f"Fetching weather for {city_name}")

            # EXTRACT
            weather_data = fetch_weather(city)

            # SAVE RAW DATA TO BRONZE
            file_path = save_raw_data(
                city_name,
                weather_data
            )

            logger.info(f"Raw data saved: {file_path}")

            # VALIDATE
            is_valid, errors = validate_weather_data(weather_data)

            if not is_valid:
                failed += 1

                for error in errors:
                    logger.error(f"{city_name}: {error}")

                continue

            logger.info(f"{city_name}: Validation successful")

            # TRANSFORM JSON INTO DICTIONARY
            transformed_record = transform_weather_data(
                weather_data,
                city_name
            )

            # COLLECT TRANSFORMED RECORDS
            records.append(transformed_record)
            logger.info(f"{city_name}: Transformation successful")
            successful += 1

        except Exception:
            failed += 1
            logger.exception(f"Pipeline failed for {city_name}")

    # STEP 2: CREATE DATAFRAME, CLEAN AND SAVE TO SILVER

    if records:

        try:
            # CREATE DATAFRAME
            df = create_weather_dataframe(records)
            logger.info("Weather DataFrame created successfully")

            # CLEAN DATAFRAME
            cleaned_df = clean_weather_dataframe(df)
            logger.info("Weather DataFrame cleaned successfully")

            # SAVE TO SILVER AS PARQUET
            output_file = save_to_parquet(cleaned_df)
            logger.info(f"Silver data saved: {output_file}")

        except Exception:
            failed += 1
            logger.exception("Silver layer processing failed")

    else:
        logger.warning("No valid weather records available for transformation")

    # STEP 3: PIPELINE SUMMARY

    logger.info("Pipeline execution completed")
    logger.info(f"Successfully processed cities: {successful}")
    logger.info(f"Failed cities: {failed}")


if __name__ == "__main__":
    main()
