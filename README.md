# NYC Taxi Data ETL & Analytics

A hands-on data engineering project that extracts, transforms, validates, and analyses NYC Yellow Taxi trip data using Python, Pandas, SQL, DuckDB, and Google BigQuery.

The project demonstrates a practical ETL workflow, including data profiling, data-quality checks, record validation, analytical SQL queries, and cloud data warehousing.

## Project Overview

The NYC Taxi dataset contains millions of taxi trip records. Real-world datasets can contain missing values, invalid timestamps, unusual trip distances, and inconsistent financial values.

This project builds an ETL pipeline to identify and handle these data-quality issues while preserving records that may still be useful for analysis.

**Key objectives:**
- Extract public NYC taxi trip data in Parquet format.
- Profile the dataset and identify data-quality issues.
- Transform and validate records using Python and Pandas.
- Separate rejected records from accepted and flagged records.
- Store processed data in Parquet format.
- Load processed data into Google BigQuery.
- Perform analytical SQL queries and join taxi-zone reference data.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.11 | ETL development |
| Pandas | Data transformation and validation |
| PyArrow | Parquet file processing |
| DuckDB | Local SQL analytics |
| Google BigQuery | Cloud data warehouse |
| SQL | Aggregations, CTEs, ranking and joins |
| Pytest | Automated testing |
| Git & GitHub | Version control |

## Dataset

**Source:** NYC Taxi & Limousine Commission (TLC)

**Dataset:** Yellow Taxi Trip Records — January 2025

**Format:** Parquet

**Source:** https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page

The original dataset contains 3,475,226 records and 20 columns, including pickup and drop-off timestamps, trip distance, passenger count, payment information, fare amounts, and pickup/drop-off location IDs.

## ETL Workflow

1. **Extract:** Read the original Parquet dataset using Pandas.
2. **Profile:** Examine data types, missing values, duplicates, distributions, and anomalies.
3. **Transform:** Remove exact duplicates, calculate trip duration, derive pickup date, and create data-quality flags.
4. **Validate:** Reject records with invalid timestamps while retaining records with warning-level quality issues.
5. **Load:** Save processed and rejected records separately as Parquet files.
6. **Analyse:** Run SQL queries using DuckDB and load the processed data into Google BigQuery for cloud-based analysis.

## Data Quality Checks

The pipeline implements the following checks:

- Missing optional fields.
- Zero or negative trip distances.
- Extreme trip distances.
- Negative financial values.
- Unusual passenger counts.
- Missing or invalid pickup/drop-off timestamps.
- Exact duplicate records.

Records are classified into three quality categories:

| Status | Meaning |
|---|---|
| Accepted | No configured quality warnings |
| Flagged | Contains one or more warning-level issues |
| Rejected | Contains an invalid timestamp |

Warning-level issues are retained for analysis rather than automatically deleting potentially meaningful records. For example, negative financial values may represent refunds or adjustments.

## Actual ETL Results

The pipeline processed the January 2025 source dataset with the following results:

| Metric | Result |
|---|---:|
| Source records | 3,475,226 |
| Duplicate records removed | 0 |
| Accepted records | 2,817,161 |
| Flagged records | 657,941 |
| Rejected records | 124 |
| Processed records | 3,475,102 |

**Data reconciliation:**

`3,475,226 = 0 + 2,817,161 + 657,941 + 124`

The accepted and flagged records are retained in the processed output. Rejected records are written separately.

### Quality Check Results

| Quality check | Records flagged |
|---|---:|
| Missing optional fields | 540,149 |
| Non-positive trip distance | 90,893 |
| Extreme trip distance | 348 |
| Negative financial values | 144,833 |
| Unusual passenger count | 24,674 |
| Invalid timestamps | 124 |

*Individual quality flags can overlap, so their counts should not be added together.*

## SQL Analytics

SQL analysis was performed using DuckDB on the processed Parquet dataset. January-only analysis produced the following results:

| Metric | Result |
|---|---:|
| January trips | 3,475,080 |
| Average trip distance | 5.86 miles |
| Average trip duration | 15.03 minutes |
| Total recorded revenue | $89,001,305.87 |
| Pickup dates analysed | 31 |

Additional SQL analysis includes:

- Daily trip and revenue trends.
- CTE-based analysis and ranking using `RANK()`.
- Top pickup zones by trip volume and revenue.
- Most frequent pickup-to-drop-off routes.
- Data-quality distribution.
- Pickup and drop-off zone lookup joins.

The taxi-zone lookup join matched all 3,475,080 January trips to both pickup and drop-off location records.

## Google BigQuery

The processed Parquet data was loaded into Google BigQuery.

**Project ID:** `nyc-taxi-et`

**Dataset:** `nyc_taxi_analytics`

**Table:** `yellow_taxi_trips_2025_01`

BigQuery was used to verify the cloud-loaded data through SQL aggregations and data-quality checks.

The January-only analytical results were compared against the local SQL analysis to validate consistency.

## Automated Testing

Pytest was used to test important transformation behaviours, including:

- Expected output columns.
- Trip-duration calculation.
- Non-positive distance flagging.
- Invalid timestamp rejection.
- Duplicate removal.
- Negative financial value flagging.

**Test result:** 6 tests passed.

Run the tests using:

```powershell
python -m pytest tests/ -v
```

## Running the Project Locally

### 1. Clone the repository

```powershell
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd nyc-taxi-etl
```

### 2. Create and activate a virtual environment

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
pip install -r requirements.txt
```

### 4. Place the source dataset

Download the January 2025 Yellow Taxi Parquet file from the official NYC TLC data source and place it in:

```text
data/raw/yellow_tripdata_2025-01.parquet
```

### 5. Run the ETL pipeline

```powershell
python src/transform_data.py
```

### 6. Validate the output

```powershell
python src/validate_output.py
```

### 7. Run automated tests

```powershell
python -m pytest tests/ -v
```

### 8. Run SQL analytics

```powershell
python src/sql_analysis.py
```

## Project Structure

```text
nyc-taxi-etl/
│
├── data/
│   ├── raw/
│   ├── processed/
│   └── rejected/
│
├── reports/
│   └── data_quality_report.json
│
├── src/
│   ├── transform_data.py
│   ├── validate_output.py
│   ├── sql_analysis.py
│   └── test_bigquery_connection.py
│
├── tests/
│   └── test_transform_data.py
│
├── requirements.txt
└── README.md
```

## Key Learning Outcomes

Through this project, I gained hands-on experience with:

- Building a Python-based ETL pipeline.
- Processing multi-million-row datasets using Pandas.
- Working with Parquet and columnar data formats.
- Implementing data-quality rules and record reconciliation.
- Writing analytical SQL queries using aggregations, joins, CTEs, and window functions.
- Loading and validating datasets in Google BigQuery.
- Writing automated tests using Pytest.

## Conclusion

This project demonstrates a practical data engineering workflow, from extracting and validating raw data to transforming it, loading it into a cloud data warehouse, and generating analytical insights using SQL.

It provided hands-on experience with Python, Pandas, SQL, data quality, ETL concepts, and Google BigQuery.