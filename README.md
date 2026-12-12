# Weather Data Engineering Pipeline

An end-to-end, local-first data engineering pipeline that extracts
weather observations from the Open-Meteo API, validates and transforms
the data, stores it using a Bronze-Silver-Gold architecture, and enables
analytical querying through DuckDB.

## Project Overview

This project demonstrates the development of a batch data engineering
pipeline using Python and analytical data storage technologies.

Weather observations are collected for five cities, processed through
multiple data layers, and transformed into analytical datasets for
querying and comparison.

**Data flow:** Open-Meteo API → Bronze (JSON) → Validation → Silver
(Parquet) → Gold (Parquet) → DuckDB → SQL Analytics.

## Architecture

``` text
                 Open-Meteo API
                       |
                       v
                Data Extraction
                       |
                       v
              +------------------+
              |   BRONZE LAYER   |
              |   Raw JSON Data  |
              +------------------+
                       |
                       v
                 Data Validation
                       |
                       v
               Data Transformation
                       |
                       v
                 Data Cleaning
                       |
                       v
              +------------------+
              |   SILVER LAYER   |
              |  Cleaned Parquet |
              +------------------+
                       |
                       v
              Gold Transformations
                       |
             +---------+----------+
             |         |          |
             v         v          v
         Weather    Daily City   Latest City
       Observations  Summary     Comparison
             |         |          |
             +---------+----------+
                       |
                       v
              +------------------+
              |    GOLD LAYER    |
              |  Parquet Datasets|
              +------------------+
                       |
                       v
                DuckDB Warehouse
                       |
                       v
                   SQL Queries
```

## Technologies Used

  Technology     Purpose
  -------------- ------------------------------------------
  Python         Pipeline development and orchestration
  Requests       REST API data extraction
  Pandas         Data transformation and cleaning
  PyArrow        Parquet file processing
  Parquet        Columnar data storage
  DuckDB         Analytical database and SQL querying
  Pytest         Unit, integration and end-to-end testing
  Git & GitHub   Version control and project management

## Data Source

The project uses the free [Open-Meteo API](https://open-meteo.com/).

Weather observations are collected for:

  City        Country
  ----------- ----------------
  Delhi       India
  Mumbai      India
  Bengaluru   India
  London      United Kingdom
  New York    United States

The pipeline collects temperature, relative humidity, apparent
temperature, precipitation, weather code, wind speed, observation
timestamp, geographic coordinates and timezone.

## Data Processing Architecture

### 1. Bronze Layer --- Raw Data

-   Extract weather information through API requests.
-   Store original API responses as JSON files.
-   Preserve source data before applying transformations.
-   Maintain raw data independently of downstream processing.

**Storage format:** JSON

### 2. Silver Layer --- Cleaned Data

-   Validate required fields, data types and acceptable value ranges.
-   Flatten nested API responses into structured records.
-   Convert timestamps and standardise observation time to UTC.
-   Derive observation dates.
-   Handle missing and invalid values.
-   Remove duplicate observations using city and UTC observation
    timestamp.
-   Store cleaned records in partitioned Parquet files.

**Partitioning strategy:**

``` text
data/
└── silver/
    └── weather_data_cleaned/
        ├── observation_date=YYYY-MM-DD/
        │   ├── city=Delhi/
        │   │   └── part-0.parquet
        │   ├── city=Mumbai/
        │   │   └── part-0.parquet
        │   └── ...
```

The Silver write process incorporates temporary writes, verification and
backup-based replacement to help preserve existing partition data if a
write fails.

**Storage format:** Partitioned Parquet

### 3. Gold Layer --- Analytical Datasets

The Gold layer produces three analytical datasets.

#### A. `gold_weather_observations`

Provides observation-level weather information with additional derived
attributes:

-   Observation hour
-   Observation month
-   Observation year
-   Temperature category

Temperature categorisation:

  Category   Temperature
  ---------- --------------------
  Cold       Below 10°C
  Mild       10°C to below 20°C
  Warm       20°C to below 30°C
  Hot        30°C and above

#### B. `gold_city_daily_summary`

Aggregates weather observations by city and local observation date.

Metrics include:

-   Average temperature
-   Minimum temperature
-   Maximum temperature
-   Average humidity
-   Total captured precipitation
-   Average wind speed
-   Observation count

**Note:** These are aggregations of observations captured by the
pipeline, not necessarily complete 24-hour weather statistics.

#### C. `gold_city_comparison`

Selects the latest available observation for each city using the UTC
observation timestamp.

This dataset enables comparisons of the latest available weather
conditions across all configured cities.

**Storage format:** Parquet

### 4. Analytical Warehouse --- DuckDB

The Gold Parquet datasets are loaded into DuckDB as analytical tables.

Tables created:

``` sql
gold_weather_observations
gold_city_daily_summary
gold_city_comparison
```

DuckDB provides a lightweight analytical SQL environment without
requiring a separate database server.

## Project Structure

``` text
weather-data-engineering-pipeline/
│
├── config/
│   ├── cities.py
│   └── logging_config.py
│
├── src/
│   ├── extraction/
│   │   ├── weather_data_extractor.py
│   │   └── save_raw_data.py
│   │
│   ├── validation/
│   │   └── weather_data_validator.py
│   │
│   ├── transformation/
│   │   ├── weather_data_transformer.py
│   │   └── weather_data_cleaner.py
│   │
│   ├── loading/
│   │   └── parquet_writer.py
│   │
│   ├── gold/
│   │   ├── gold_transformer.py
│   │   └── gold_writer.py
│   │
│   ├── database/
│   │   ├── duckdb_manager.py
│   │   └── query_runner.py
│   │
│   ├── main.py
│   └── run_gold.py
│
├── tests/
│   ├── test_data_flattener.py
│   ├── test_weather_data_validator.py
│   ├── test_weather_transformation.py
│   ├── test_pipeline_integration.py
│   ├── test_gold_transformation.py
│   ├── test_gold_storage.py
│   └── test_end_to_end_pipeline.py
│
├── data/
│   ├── bronze/
│   ├── silver/
│   ├── gold/
│   └── warehouse/
│
├── requirements.txt
├── pytest.ini
└── README.md
```

*The structure above represents the main project modules; generated data
directories are created during execution.*

## Getting Started

### Prerequisites

-   Python 3.10 or later
-   pip
-   Git

### 1. Clone the repository

``` bash
git clone https://github.com/CHEEMS-1206/weather-data-engineering-pipeline.git

cd weather-data-engineering-pipeline
```

### 2. Create a virtual environment

**Windows:**

``` bash
python -m venv .venv

.venv\Scripts\activate
```

**Linux / macOS:**

``` bash
python3 -m venv .venv

source .venv/bin/activate
```

### 3. Install dependencies

``` bash
pip install -r requirements.txt
```

### 4. Execute the pipeline

``` bash
python -m src.main
```

This executes the complete workflow:

1.  Extract weather data from Open-Meteo.
2.  Save raw JSON responses in Bronze.
3.  Validate incoming data.
4.  Transform and clean records.
5.  Save cleaned data in Silver.
6.  Generate Gold analytical datasets.
7.  Load Gold datasets into DuckDB.

### 5. Execute SQL queries

``` bash
python -m src.database.query_runner
```

You can also query the DuckDB database directly using Python:

``` python
from src.database.query_runner import execute_query

query = """
SELECT
    city,
    temperature_celsius,
    observation_time_utc
FROM gold_city_comparison
ORDER BY temperature_celsius DESC;
"""

result = execute_query(query)

print(result)
```

## Testing

The project uses Pytest for automated testing.

Run the complete test suite:

``` bash
python -m pytest -v
```

### Current Test Coverage

**19 automated tests passing.**

Tests cover:

-   Weather data transformation.
-   Input validation and invalid data handling.
-   Duplicate prevention across repeated executions.
-   API failure isolation.
-   Silver storage reliability.
-   Gold analytical transformations.
-   Gold Parquet storage.
-   DuckDB table creation.
-   End-to-end pipeline execution.

## Engineering Considerations

  -----------------------------------------------------------------------
  Decision                            Reason
  ----------------------------------- -----------------------------------
  Bronze-Silver-Gold architecture     Separation of raw, cleaned and
                                      analytical data

  JSON for Bronze                     Preservation of original API
                                      responses

  Parquet for Silver and Gold         Efficient columnar analytical
                                      storage

  Pandas                              Simple and effective processing for
                                      the current data volume

  DuckDB                              Local analytical querying without
                                      server infrastructure

  UTC timestamps                      Consistent comparison across
                                      different timezones

  Deduplication                       Avoid repeated city-time
                                      observations

  Pytest                              Automated verification of pipeline
                                      behaviour
  -----------------------------------------------------------------------

## Current Scope and Future Enhancements

The current implementation focuses on a locally executable,
batch-oriented data pipeline.

Potential future improvements include:

-   Historical weather data ingestion and backfilling.
-   Automated recovery of failed or missing records.
-   Retry mechanisms and API rate-limit handling.
-   Improved incremental processing and Gold refresh strategies.
-   Execution tracking, structured logging and monitoring.
-   Docker containerisation and Docker Compose.
-   Workflow orchestration using Apache Airflow or Prefect.
-   Cloud-compatible storage abstractions and eventual object storage
    integration.
-   CI/CD automation using GitHub Actions.

The architecture is intended to evolve towards cloud deployment without
making cloud infrastructure a prerequisite for local development.

## Project Status

  Area                     Status
  ------------------------ ------------------------
  Core pipeline            Implemented
  Automated testing        19 tests passing
  Execution model          Local batch processing
  Containerisation         Planned
  Workflow orchestration   Planned
  Cloud deployment         Future scope

------------------------------------------------------------------------

**Author:** Priyanshu Singh

**Repository:**
[weather-data-engineering-pipeline](https://github.com/CHEEMS-1206/weather-data-engineering-pipeline)
