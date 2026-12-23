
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


def main():

    print("Loading ETL output files...")

    processed = pd.read_parquet(PROCESSED_FILE)
    rejected = pd.read_parquet(REJECTED_FILE)

    with open(REPORT_FILE, "r", encoding="utf-8") as file:
        report = json.load(file)

    print("\n===== OUTPUT VALIDATION =====")

    # 1. Record count validation
    total_output = len(processed) + len(rejected)

    print(f"Processed rows: {len(processed):,}")
    print(f"Rejected rows: {len(rejected):,}")
    print(f"Combined output rows: {total_output:,}")
    print(f"Expected source rows after deduplication: "
          f"{report['records_after_deduplication']:,}")

    assert total_output == report["records_after_deduplication"]

    # 2. Status validation
    assert not (processed["quality_status"] == "rejected").any()
    assert (rejected["quality_status"] == "rejected").all()

    print("\nRecord status validation: PASSED")

    # 3. Timestamp validation
    invalid_processed = (
        processed["tpep_dropoff_datetime"]
        < processed["tpep_pickup_datetime"]
    ).sum()

    invalid_rejected = (
        rejected["tpep_dropoff_datetime"]
        < rejected["tpep_pickup_datetime"]
    ).sum()

    print(f"Invalid timestamps in processed data: {invalid_processed}")
    print(f"Invalid timestamps in rejected data: {invalid_rejected}")

    assert invalid_processed == 0
    assert invalid_rejected == len(rejected)

    print("Timestamp validation: PASSED")

    # 4. Quality status distribution
    print("\n===== PROCESSED STATUS DISTRIBUTION =====")

    print(processed["quality_status"].value_counts())

    # 5. Check output columns
    print("\n===== OUTPUT SCHEMA =====")

    print(f"Total columns: {len(processed.columns)}")
    print(processed.dtypes)

    # 6. Missing optional values should be preserved
    print("\n===== OPTIONAL FIELD NULL CHECK =====")

    optional_columns = [
        "passenger_count",
        "RatecodeID",
        "store_and_fwd_flag",
        "congestion_surcharge",
        "Airport_fee"
    ]

    print(processed[optional_columns].isna().sum())

    print("\nAll independent validation checks passed!")


if __name__ == "__main__":
    main()
