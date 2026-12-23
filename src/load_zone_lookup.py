
from pathlib import Path
from google.cloud import bigquery

PROJECT_ID = "nyc-taxi-et"
DATASET_ID = "nyc_taxi_analytics"
TABLE_ID = "taxi_zone_lookup"

PROJECT_DIR = Path(__file__).resolve().parent.parent
CSV_FILE = PROJECT_DIR / "data" / "raw" / "taxi_zone_lookup.csv"

FULL_TABLE_ID = f"{PROJECT_ID}.{DATASET_ID}.{TABLE_ID}"

if not CSV_FILE.exists():
    raise FileNotFoundError(f"CSV file not found: {CSV_FILE}")

client = bigquery.Client(project=PROJECT_ID)

dataset = client.get_dataset(
    f"{PROJECT_ID}.{DATASET_ID}"
)

job_config = bigquery.LoadJobConfig(
    source_format=bigquery.SourceFormat.CSV,
    skip_leading_rows=1,
    autodetect=True,
    write_disposition=bigquery.WriteDisposition.WRITE_TRUNCATE
)

print("Uploading taxi zone lookup...")

with open(CSV_FILE, "rb") as csv_file:
    load_job = client.load_table_from_file(
        csv_file,
        FULL_TABLE_ID,
        job_config=job_config,
        location=dataset.location
    )

load_job.result()

table = client.get_table(FULL_TABLE_ID)

print("Upload successful!")
print(f"Table: {table.full_table_id}")
print(f"Rows loaded: {table.num_rows}")
print(f"Columns: {len(table.schema)}")
