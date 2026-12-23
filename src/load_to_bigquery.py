
from pathlib import Path

from google.cloud import bigquery


# --------------------------------------------------
# 1. Configuration
# --------------------------------------------------

PROJECT_ID = "nyc-taxi-et"
DATASET_ID = "nyc_taxi_analytics"
TABLE_ID = "yellow_taxi_trips_2025_01"

PROJECT_DIR = Path(__file__).resolve().parent.parent

PROCESSED_FILE = (
    PROJECT_DIR
    / "data"
    / "processed"
    / "yellow_taxi_2025_01_processed.parquet"
)

FULL_TABLE_ID = f"{PROJECT_ID}.{DATASET_ID}.{TABLE_ID}"


# --------------------------------------------------
# 2. Validate source file
# --------------------------------------------------

if not PROCESSED_FILE.exists():
    raise FileNotFoundError(
        f"Processed file not found: {PROCESSED_FILE}"
    )

file_size_mb = PROCESSED_FILE.stat().st_size / (1024 * 1024)

print("Source file found.")
print(f"File: {PROCESSED_FILE.name}")
print(f"Size: {file_size_mb:.2f} MB")


# --------------------------------------------------
# 3. Connect to BigQuery
# --------------------------------------------------

client = bigquery.Client(project=PROJECT_ID)

dataset = client.get_dataset(
    f"{PROJECT_ID}.{DATASET_ID}"
)

print("\nConnected to BigQuery.")
print(f"Dataset: {DATASET_ID}")
print(f"Location: {dataset.location}")


# --------------------------------------------------
# 4. Configure Parquet load job
# --------------------------------------------------

job_config = bigquery.LoadJobConfig(
    source_format=bigquery.SourceFormat.PARQUET,
    write_disposition=bigquery.WriteDisposition.WRITE_TRUNCATE,
)


# --------------------------------------------------
# 5. Load data into BigQuery
# --------------------------------------------------

print("\nStarting Parquet upload...")

with open(PROCESSED_FILE, "rb") as parquet_file:

    load_job = client.load_table_from_file(
        parquet_file,
        FULL_TABLE_ID,
        job_config=job_config,
        location=dataset.location,
    )

print(f"Load job submitted: {load_job.job_id}")

load_job.result()

print("\nData loading completed successfully!")


# --------------------------------------------------
# 6. Verify loaded table
# --------------------------------------------------

table = client.get_table(FULL_TABLE_ID)

print("\nBigQuery Table Verification")
print("---------------------------")
print(f"Table: {table.table_id}")
print(f"Rows loaded: {table.num_rows:,}")
print(f"Columns: {len(table.schema)}")

print("\nColumn names and data types:")

for field in table.schema:
    print(f"{field.name}: {field.field_type}")

print("\nETL to BigQuery completed successfully!")
