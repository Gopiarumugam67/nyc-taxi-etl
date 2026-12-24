
from pathlib import Path

from google.cloud import bigquery
import pyarrow.parquet as pq


# --------------------------------------------------
# 1. Configuration
# --------------------------------------------------

PROJECT_ID = "nyc-taxi-et"
DATASET_ID = "nyc_taxi_analytics"
TABLE_ID = "yellow_taxi_trips_2025_01_sandbox"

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

def main():

    if not PROCESSED_FILE.exists():
        raise FileNotFoundError(
            f"Processed file not found: {PROCESSED_FILE}"
        )

    file_size_mb = PROCESSED_FILE.stat().st_size / (1024 * 1024)

    # Read Parquet metadata without loading the full dataset.
    parquet_metadata = pq.ParquetFile(PROCESSED_FILE)
    expected_rows = parquet_metadata.metadata.num_rows

    print("Source file validated.")
    print(f"File: {PROCESSED_FILE.name}")
    print(f"Size: {file_size_mb:.2f} MB")
    print(f"Expected records: {expected_rows:,}")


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

    # BigQuery Sandbox-compatible configuration.
    # This destination table is intentionally not partitioned.

    job_config = bigquery.LoadJobConfig(
    source_format=bigquery.SourceFormat.PARQUET,
    write_disposition=bigquery.WriteDisposition.WRITE_TRUNCATE,
    )


    # Note:
    # No explicit partition expiration is configured here.
    # BigQuery Sandbox applies its own retention restrictions.


    # --------------------------------------------------
    # 5. Load data into BigQuery
    # --------------------------------------------------

    print("\nStarting BigQuery upload...")
    print(f"Destination: {FULL_TABLE_ID}")

    with open(PROCESSED_FILE, "rb") as parquet_file:

        load_job = client.load_table_from_file(
            parquet_file,
            FULL_TABLE_ID,
            job_config=job_config,
            location=dataset.location,
        )

    print(f"Load job submitted: {load_job.job_id}")

    load_job.result()

    if load_job.errors:
        raise RuntimeError(
            f"BigQuery load failed: {load_job.errors}"
        )

    print("\nLoad job completed.")
    print(f"Rows reported by BigQuery: {load_job.output_rows:,}")

    if load_job.output_rows != expected_rows:
        raise RuntimeError(
            "Record count mismatch between source and BigQuery load."
        )


    # --------------------------------------------------
    # 6. Verify destination table
    # --------------------------------------------------

    table = client.get_table(FULL_TABLE_ID)

    # Run an exact destination count rather than relying
    # only on table metadata.
    count_query = f"""
        SELECT COUNT(*) AS total_rows
        FROM `{FULL_TABLE_ID}`
    """

    query_job = client.query(
        count_query,
        location=dataset.location,
    )

    actual_rows = next(iter(query_job.result())).total_rows

    if actual_rows != expected_rows:
        raise RuntimeError(
            f"Destination verification failed. "
            f"Expected {expected_rows:,}, found {actual_rows:,}."
        )


    # --------------------------------------------------
    # 7. Final report
    # --------------------------------------------------

    print("\n" + "=" * 45)
    print("BIGQUERY LOAD AND VALIDATION REPORT")
    print("=" * 45)

    print(f"Table: {table.table_id}")
    print(f"Expected rows: {expected_rows:,}")
    print(f"Loaded rows: {load_job.output_rows:,}")
    print(f"Verified rows: {actual_rows:,}")
    print(f"Columns: {len(table.schema)}")
    print("Partitioning: Not enabled (BigQuery Sandbox compatibility)")

    print("\nAll BigQuery validations passed!")
    print("ETL pipeline completed successfully.")


if __name__ == "__main__":
    main()
