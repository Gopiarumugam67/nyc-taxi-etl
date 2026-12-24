![Python Tests](https://github.com/Gopiarumugam67/nyc-taxi-etl/actions/workflows/tests.yml/badge.svg)

# NYC Taxi Data ETL & Analytics

A hands-on **Data Engineering project** that builds an end-to-end ETL pipeline for NYC Yellow Taxi trip data using Python, Pandas, DuckDB, SQL, and Google BigQuery.

The project demonstrates real-world data engineering practices, including large-scale data processing, data profiling, data-quality validation, transformation, analytical SQL, cloud data warehousing, and automated testing.

## Project Overview

Real-world datasets often contain missing values, invalid timestamps, duplicate records, unusual trip distances, and inconsistent financial values.

This project processes millions of NYC Yellow Taxi trip records through a structured ETL pipeline, applying data-quality rules while preserving potentially useful records for further analysis.

**Key objectives:**

- Extract public NYC taxi trip data in Parquet format.
- Profile datasets and identify data-quality issues.
- Transform and validate records using Python and Pandas.
- Classify records into accepted, flagged, and rejected categories.
- Store processed data in Parquet format.
- Load processed data into Google BigQuery.
- Perform analytical SQL queries using DuckDB and BigQuery.
- Validate data consistency through record reconciliation and automated tests.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.11 | ETL development |
| Pandas | Data processing and transformation |
| PyArrow | Parquet file processing |
| DuckDB | Local SQL analytics |
| Google BigQuery | Cloud data warehouse |
| SQL | Aggregations, joins, CTEs and window functions |
| Pytest | Automated testing |
| Git & GitHub | Version control |

## Dataset

**Source:** NYC Taxi & Limousine Commission (TLC)  
**Dataset:** Yellow Taxi Trip Records — January 2025  
**Format:** Parquet  
**Official source:** https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page

The original dataset contains **3,475,226 records and 20 columns**, including pickup and drop-off timestamps, trip distance, passenger count, payment information, fare amounts, and location IDs.

## ETL Architecture and Workflow

The project follows a structured Extract, Transform, and Load workflow.

1. **Extract:** Read the original Parquet dataset using Pandas.
2. **Profile:** Analyse data types, missing values, duplicates, distributions, and anomalies.
3. **Transform:** Remove exact duplicates, calculate trip duration, derive pickup dates, and generate data-quality flags.
4. **Validate:** Reject records with invalid timestamps while retaining records with warning-level quality issues.
5. **Load:** Save processed and rejected records separately in Parquet format.
6. **Analyse:** Execute SQL analytics using DuckDB and load processed records into Google BigQuery.

### High-level ETL Architecture

```mermaid
flowchart TD
    A["NYC TLC Yellow Taxi Dataset<br/>Parquet"] --> B["Extract using Pandas"]
    B --> C["Data Profiling"]
    C --> D["Data Transformation"]
    D --> E["Data Quality Validation"]

    E --> F["Accepted Records"]
    E --> G["Flagged Records"]
    E --> H["Rejected Records"]

    F --> I["Processed Parquet"]
    G --> I
    H --> J["Rejected Parquet"]

    I --> K["DuckDB SQL Analytics"]
    I --> L["Google BigQuery"]

    K --> M["Business Insights"]
    L --> N["Cloud SQL Validation"]
```

## Data Quality Checks

The pipeline implements the following validation rules:

- Missing optional fields.
- Zero or negative trip distances.
- Extreme trip distances.
- Negative financial values.
- Unusual passenger counts.
- Missing or invalid pickup/drop-off timestamps.
- Exact duplicate records.

Records are classified into three categories:

| Status | Description |
|---|---|
| Accepted | No configured quality warnings |
| Flagged | Contains one or more warning-level issues |
| Rejected | Contains an invalid timestamp |

Warning-level records are retained for analysis rather than automatically discarded. For example, negative financial values may represent refunds or adjustments and therefore require further investigation.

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

**Record reconciliation:**

`3,475,226 = 0 + 2,817,161 + 657,941 + 124`

Accepted and flagged records are retained in the processed output. Rejected records are stored separately.

### Data Quality Results

| Quality check | Records flagged |
|---|---:|
| Missing optional fields | 540,149 |
| Non-positive trip distance | 90,893 |
| Extreme trip distance | 348 |
| Negative financial values | 144,833 |
| Unusual passenger count | 24,674 |
| Invalid timestamps | 124 |

*Individual quality flags can overlap. Therefore, their counts should not be added together to calculate the total number of flagged records.*

## SQL Analytics Using DuckDB

DuckDB was used to perform SQL analysis directly on the processed Parquet dataset.

The January-only analysis produced the following results:

| Metric | Result |
|---|---:|
| January trips | 3,475,080 |
| Average trip distance | 5.86 miles |
| Average trip duration | 15.03 minutes |
| Total recorded revenue | $89,001,305.87 |
| Distinct pickup dates | 31 |

### Analytical Queries Implemented

- Daily trip volume and revenue trends.
- CTE-based analysis.
- Ranking using the `RANK()` window function.
- Top pickup zones by trip volume and revenue.
- Most frequent pickup-to-drop-off routes.
- Data-quality distribution.
- Pickup and drop-off taxi-zone lookup joins.

The taxi-zone lookup join matched all **3,475,080 January trips** to both pickup and drop-off location records.

## Google BigQuery Integration

The processed Parquet dataset was loaded into Google BigQuery for cloud-based storage and analysis.

| Configuration | Value |
|---|---|
| GCP Project ID | `nyc-taxi-et` |
| BigQuery Dataset | `nyc_taxi_analytics` |
| Trips Table | `yellow_taxi_trips_2025_01_sandbox` |
| Taxi Zone Lookup | `taxi_zone_lookup` |
| Dataset Location | `asia-south1` |
| Partitioning | Not enabled — Sandbox compatibility |

### BigQuery Load Validation

The Python BigQuery loader uses the Google Cloud BigQuery client to upload the processed Parquet dataset.

The loader implements:

- Source-file existence and metadata validation.
- Parquet row-count verification using PyArrow.
- BigQuery load-job execution.
- Load-job error checking.
- Source-to-destination record-count comparison.
- Independent destination `COUNT(*)` verification.

**Actual BigQuery upload results:**

| Validation | Result |
|---|---:|
| Expected source records | 3,475,102 |
| Rows reported by BigQuery | 3,475,102 |
| Destination verified records | 3,475,102 |
| Record-count mismatch | 0 |
| Table columns | 29 |

The destination table is intentionally non-partitioned to remain compatible with BigQuery Sandbox restrictions.

The full processed dataset contains 3,475,102 records. The January-only SQL analysis contains 3,475,080 records because 22 processed records have pickup dates outside January 2025. These records are retained in the full dataset and excluded from January-only analytics.

## Project Execution Evidence

The following screenshots demonstrate the actual execution and validation of the ETL pipeline.

### 1. BigQuery Validation

![BigQuery Validation](screenshots/bigquery-validation.png)

Successful BigQuery query execution showing the processed table's record counts and quality metrics.

### 2. Data Quality Report

![Data Quality Report](screenshots/data-quality-report.png)

Generated data-quality report showing record classification and validation results.

### 3. SQL Analytics

![SQL Analytics](screenshots/sql-analytics.png)

DuckDB analytical output showing January trip metrics and daily business analysis.

### 4. Automated Testing

![Pytest Results](screenshots/pytest-results.png)

Pytest execution confirming that all **17 automated tests passed**.

## Automated Testing

Pytest is used to validate ETL transformation behaviours and independent output-validation logic.

The project contains **17 automated tests**.

### Transformation Tests — 11

- Expected output columns.
- Trip-duration calculation.
- Non-positive distance flagging.
- Invalid timestamp rejection.
- Duplicate record removal.
- Negative financial value flagging.
- Preservation of missing optional values.
- Extreme-distance flagging.
- Unusual passenger counts.
- Multiple simultaneous quality flags.

### Output Validation Tests — 6

- Valid outputs pass validation.
- Record-count mismatch detection.
- Processed records cannot contain rejected status.
- Rejected records must have rejected status.
- Processed records cannot contain invalid timestamps.
- Rejected records must have invalid timestamps.

**Latest test execution result: 17 passed.**

Run the test suite:

```powershell
python -m pytest tests/ -v
```

## Running the Project Locally

### 1. Clone the repository

```powershell
git clone https://github.com/Gopiarumugam67/nyc-taxi-etl.git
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

### 4. Download the dataset

Download the January 2025 Yellow Taxi Parquet file from the official NYC TLC data source.

Place it inside:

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

### 8. Execute SQL analytics

```powershell
python src/sql_analysis.py
```

### 9. Load processed data into BigQuery

```powershell
python src/load_to_bigquery.py
```

**Note:** BigQuery loading requires Google Cloud authentication and appropriate project permissions. Never commit credentials, private keys, or authentication files to GitHub.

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
├── screenshots/
│   ├── bigquery-validation.png
│   ├── data-quality-report.png
│   ├── sql-analytics.png
│   └── pytest-results.png
│
├── src/
│   ├── inspect_data.py
│   ├── inspect_zone_lookup.py
│   ├── transform_data.py
│   ├── validate_output.py
│   ├── sql_analysis.py
│   ├── load_to_bigquery.py
│   ├── load_zone_lookup.py
│   └── test_bigquery_connection.py
│
├── tests/
│   ├── test_transform_data.py
│   └── test_validate_output.py
│
├── requirements.txt
├── pyproject.toml
├── .gitignore
└── README.md
```

## Key Learning Outcomes

Through this project, I gained practical experience in:

- Developing a Python-based ETL pipeline.
- Processing multi-million-row datasets using Pandas.
- Working with Parquet and columnar data formats.
- Implementing data-quality validation and record reconciliation.
- Writing analytical SQL using aggregations, joins, CTEs, and window functions.
- Integrating Python pipelines with Google BigQuery.
- Validating cloud-loaded data against local analytical results.
- Writing automated tests using Pytest.
- Managing source code and project documentation using Git and GitHub.

## Conclusion

This project demonstrates an end-to-end data engineering workflow, from extracting and profiling raw data to transforming records, enforcing data-quality rules, loading data into a cloud data warehouse, and generating analytical insights.

It provided hands-on experience with Python, Pandas, SQL, DuckDB, Parquet, Google BigQuery, and automated data validation.

**GitHub Repository:** https://github.com/Gopiarumugam67/nyc-taxi-etl