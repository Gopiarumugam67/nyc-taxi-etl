
from google.cloud import bigquery

PROJECT_ID = "nyc-taxi-et"  # Replace with the exact ID from Step 2

try:
    client = bigquery.Client(project=PROJECT_ID)

    print("BigQuery authentication successful!")
    print(f"Connected project: {client.project}")

    datasets = list(client.list_datasets())

    print("\nAvailable datasets:")
    for dataset in datasets:
        print(f"- {dataset.dataset_id}")

except Exception as error:
    print("BigQuery connection failed.")
    print(f"Error: {error}")
