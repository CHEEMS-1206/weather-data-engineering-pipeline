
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
from src.loading.parquet_writer import save_to_parquet

from src.run_gold import run_gold_pipeline


logger = get_logger("weather_pipeline")


def main():

    # PIPELINE COUNTERS
    stats = {
        "cities_total": len(CITIES),
        "fetched": 0,
        "bronze_saved": 0,
        "validated": 0,
        "transformed": 0,
        "silver_saved": 0,
        "failed": 0
    }

    records = []

    logger.info("=" * 60)
    logger.info("WEATHER DATA PIPELINE STARTED")
    logger.info("=" * 60)

    # STEP 1: EXTRACT, SAVE BRONZE, VALIDATE AND TRANSFORM

    for city in CITIES:

        city_name = city["city"]

        logger.info(f"Processing city: {city_name}")

        try:
            # 1. Extract
            weather_data = fetch_weather(city)
            stats["fetched"] += 1

            logger.info(f"{city_name}: Weather data fetched")

            # 2. Save raw response to Bronze
            raw_file = save_raw_data(city_name, weather_data)
            stats["bronze_saved"] += 1

            logger.info(f"{city_name}: Bronze data saved: {raw_file}")

            # 3. Validate
            is_valid, errors = validate_weather_data(weather_data)

            if not is_valid:
                stats["failed"] += 1

                for error in errors:
                    logger.error(f"{city_name}: Validation error: {error}")

                continue

            stats["validated"] += 1
            logger.info(f"{city_name}: Validation successful")

            # 4. Transform
            transformed_record = transform_weather_data(
                weather_data,
                city_name
            )

            records.append(transformed_record)
            stats["transformed"] += 1

            logger.info(f"{city_name}: Transformation successful")

        except Exception:
            stats["failed"] += 1
            logger.exception(f"{city_name}: Processing failed")

    # STEP 2: CREATE DATAFRAME, CLEAN AND SAVE TO SILVER

    if records:

        try:
            # 5. Create DataFrame
            df = create_weather_dataframe(records)

            logger.info(
                f"DataFrame created with {len(df)} records"
            )

            # 6. Clean DataFrame
            cleaned_df = clean_weather_dataframe(df)

            logger.info(
                f"DataFrame cleaned: {len(cleaned_df)} records"
            )

            # 7. Save to Silver
            output_dir = save_to_parquet(cleaned_df)

            stats["silver_saved"] = cleaned_df["city"].nunique()

            logger.info(
                f"Silver data successfully saved: {output_dir}"
            )

            logger.info("Starting Gold and DuckDB processing")

            run_gold_pipeline()

            logger.info("Gold and DuckDB processing completed")

        except Exception:
            stats["failed"] += 1
            logger.exception("Silver layer processing failed")

    else:
        logger.warning(
            "No valid records available for Silver processing"
        )

    # STEP 3: PIPELINE SUMMARY

    logger.info("=" * 60)
    logger.info("WEATHER DATA PIPELINE SUMMARY")
    logger.info("=" * 60)

    logger.info(f"Total cities          : {stats['cities_total']}")
    logger.info(f"Successfully fetched  : {stats['fetched']}")
    logger.info(f"Bronze files saved    : {stats['bronze_saved']}")
    logger.info(f"Validation passed     : {stats['validated']}")
    logger.info(f"Records transformed   : {stats['transformed']}")
    logger.info(f"Cities saved to Silver: {stats['silver_saved']}")
    logger.info(f"Failed stages         : {stats['failed']}")

    logger.info("=" * 60)
    logger.info("WEATHER DATA PIPELINE COMPLETED")
    logger.info("=" * 60)


if __name__ == "__main__":
    main()
