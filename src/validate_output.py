
import json
from pathlib import Path

import pandas as pd


PROJECT_DIR = Path(__file__).resolve().parent.parent

PROCESSED_FILE = (
    PROJECT_DIR / "data" / "processed"
    / "yellow_taxi_2025_01_processed.parquet"
)

REJECTED_FILE = (
    PROJECT_DIR / "data" / "rejected"
    / "yellow_taxi_2025_01_rejected.parquet"
)

REPORT_FILE = PROJECT_DIR / "reports" / "data_quality_report.json"


def validate_outputs(processed, rejected, report):
    """Validate ETL output counts, statuses, and timestamps."""

    # 1. Record count validation
    total_output = len(processed) + len(rejected)

    assert total_output == report["records_after_deduplication"], (
        "Record count reconciliation failed"
    )

    # 2. Status validation
    assert not (processed["quality_status"] == "rejected").any(), (
        "Processed data contains rejected records"
    )

    assert (rejected["quality_status"] == "rejected").all(), (
        "Rejected data contains non-rejected records"
    )

    # 3. Timestamp validation
    invalid_processed = (
        processed["tpep_dropoff_datetime"]
        < processed["tpep_pickup_datetime"]
    ).sum()

    invalid_rejected = (
        rejected["tpep_dropoff_datetime"]
        < rejected["tpep_pickup_datetime"]
    ).sum()

    assert invalid_processed == 0, (
        "Processed data contains invalid timestamps"
    )

    assert invalid_rejected == len(rejected), (
        "Not all rejected records have invalid timestamps"
    )

    return True


def main():
    print("Loading ETL output files...")

    processed = pd.read_parquet(PROCESSED_FILE)
    rejected = pd.read_parquet(REJECTED_FILE)

    with open(REPORT_FILE, "r", encoding="utf-8") as file:
        report = json.load(file)

    print("\n===== OUTPUT VALIDATION =====")

    print(f"Processed rows: {len(processed):,}")
    print(f"Rejected rows: {len(rejected):,}")

    validate_outputs(processed, rejected, report)

    print("\nRecord count validation: PASSED")
    print("Record status validation: PASSED")
    print("Timestamp validation: PASSED")

    print("\n===== PROCESSED STATUS DISTRIBUTION =====")
    print(processed["quality_status"].value_counts())

    print("\n===== OUTPUT SCHEMA =====")
    print(f"Total columns: {len(processed.columns)}")
    print(processed.dtypes)

    optional_columns = [
        "passenger_count",
        "RatecodeID",
        "store_and_fwd_flag",
        "congestion_surcharge",
        "Airport_fee"
    ]

    print("\n===== OPTIONAL FIELD NULL CHECK =====")
    print(processed[optional_columns].isna().sum())

    print("\nAll independent validation checks passed!")


if __name__ == "__main__":
    main()
