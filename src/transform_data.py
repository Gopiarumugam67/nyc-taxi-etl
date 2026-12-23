
import json
from pathlib import Path

import pandas as pd


# --------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parent.parent

RAW_FILE = PROJECT_DIR / "data" / "raw" / "yellow_tripdata_2025-01.parquet"

PROCESSED_DIR = PROJECT_DIR / "data" / "processed"
REJECTED_DIR = PROJECT_DIR / "data" / "rejected"
REPORTS_DIR = PROJECT_DIR / "reports"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
REJECTED_DIR.mkdir(parents=True, exist_ok=True)
REPORTS_DIR.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# 2. EXTRACT
# --------------------------------------------------

def extract_data():

    print("Starting data extraction...")

    df = pd.read_parquet(RAW_FILE)

    print(f"Source records loaded: {len(df):,}")

    return df


# --------------------------------------------------
# 3. TRANSFORM AND VALIDATE
# --------------------------------------------------

def transform_data(df):

    print("\nStarting data transformation...")

    source_rows = len(df)

    # Remove exact duplicate records
    duplicate_mask = df.duplicated(keep="first")
    duplicates_removed = int(duplicate_mask.sum())

    df = df.loc[~duplicate_mask].copy()

    print(f"Duplicate records removed: {duplicates_removed:,}")

    # Calculate the extreme-distance threshold from profiling.
    # This is a warning threshold, not a rejection rule.
    extreme_distance_threshold = float(
        df["trip_distance"].quantile(0.9999)
    )

    # --------------------------------------------------
    # DATA QUALITY FLAGS
    # --------------------------------------------------

    # Missing optional information
    optional_columns = [
        "passenger_count",
        "RatecodeID",
        "store_and_fwd_flag",
        "congestion_surcharge",
        "Airport_fee"
    ]

    df["flag_missing_optional_fields"] = (
        df[optional_columns].isna().any(axis=1)
    )

    # Zero or negative trip distance
    df["flag_nonpositive_distance"] = (
        df["trip_distance"] <= 0
    )

    # Extremely large trip distance
    df["flag_extreme_distance"] = (
        df["trip_distance"] > extreme_distance_threshold
    )

    # Negative monetary values
    financial_columns = [
        "fare_amount",
        "extra",
        "mta_tax",
        "tip_amount",
        "tolls_amount",
        "improvement_surcharge",
        "total_amount",
        "congestion_surcharge",
        "Airport_fee",
        "cbd_congestion_fee"
    ]

    df["flag_negative_financial_value"] = (
        df[financial_columns].lt(0).any(axis=1)
    )

    # Unusual passenger counts
    df["flag_unusual_passenger_count"] = (
        (df["passenger_count"] == 0)
        | (df["passenger_count"] > 6)
    )

    # --------------------------------------------------
    # REJECTION RULE
    # --------------------------------------------------

    df["reject_invalid_timestamp"] = (
        df["tpep_pickup_datetime"].isna()
        | df["tpep_dropoff_datetime"].isna()
        | (
            df["tpep_dropoff_datetime"]
            < df["tpep_pickup_datetime"]
        )
    )

    # --------------------------------------------------
    # DERIVED COLUMNS
    # --------------------------------------------------

    df["trip_duration_minutes"] = (
        df["tpep_dropoff_datetime"]
        - df["tpep_pickup_datetime"]
    ).dt.total_seconds() / 60

    df["pickup_date"] = (
    df["tpep_pickup_datetime"].dt.date
    )

    # --------------------------------------------------
    # ASSIGN QUALITY STATUS
    # --------------------------------------------------

    flag_columns = [
        "flag_missing_optional_fields",
        "flag_nonpositive_distance",
        "flag_extreme_distance",
        "flag_negative_financial_value",
        "flag_unusual_passenger_count"
    ]

    has_warning = df[flag_columns].any(axis=1)

    df["quality_status"] = "accepted"

    df.loc[has_warning, "quality_status"] = "flagged"

    # Rejection takes priority over warning status
    df.loc[
        df["reject_invalid_timestamp"],
        "quality_status"
    ] = "rejected"

    return df, source_rows, duplicates_removed, extreme_distance_threshold


# --------------------------------------------------
# 4. LOAD
# --------------------------------------------------

def load_data(
    df,
    source_rows,
    duplicates_removed,
    extreme_distance_threshold
):

    print("\nStarting data loading...")

    processed_df = df[
        df["quality_status"] != "rejected"
    ]

    rejected_df = df[
        df["quality_status"] == "rejected"
    ]

    processed_file = (
        PROCESSED_DIR / "yellow_taxi_2025_01_processed.parquet"
    )

    rejected_file = (
        REJECTED_DIR / "yellow_taxi_2025_01_rejected.parquet"
    )

    processed_df.to_parquet(
        processed_file,
        index=False
    )

    rejected_df.to_parquet(
        rejected_file,
        index=False
    )

    # --------------------------------------------------
    # QUALITY REPORT
    # --------------------------------------------------

    status_counts = (
        df["quality_status"]
        .value_counts()
        .to_dict()
    )

    flag_counts = {
        column: int(df[column].sum())
        for column in [
            "flag_missing_optional_fields",
            "flag_nonpositive_distance",
            "flag_extreme_distance",
            "flag_negative_financial_value",
            "flag_unusual_passenger_count",
            "reject_invalid_timestamp"
        ]
    }

    report = {
        "source_rows": int(source_rows),
        "duplicates_removed": int(duplicates_removed),
        "records_after_deduplication": int(len(df)),
        "accepted_records": int(status_counts.get("accepted", 0)),
        "flagged_records": int(status_counts.get("flagged", 0)),
        "rejected_records": int(status_counts.get("rejected", 0)),
        "processed_records": int(len(processed_df)),
        "extreme_distance_threshold_miles": (
            extreme_distance_threshold
        ),
        "quality_flag_counts": flag_counts
    }

    report_file = REPORTS_DIR / "data_quality_report.json"

    with open(report_file, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    print("\n===== ETL SUMMARY =====")

    print(f"Source records: {source_rows:,}")
    print(f"Duplicates removed: {duplicates_removed:,}")
    print(f"Accepted records: {status_counts.get('accepted', 0):,}")
    print(f"Flagged records: {status_counts.get('flagged', 0):,}")
    print(f"Rejected records: {status_counts.get('rejected', 0):,}")
    print(f"Processed records: {len(processed_df):,}")

    print("\n===== QUALITY FLAG COUNTS =====")

    for name, count in flag_counts.items():
        print(f"{name}: {count:,}")

    print("\n===== OUTPUT FILES =====")

    print(f"Processed data: {processed_file}")
    print(f"Rejected data: {rejected_file}")
    print(f"Quality report: {report_file}")

    print("\nETL pipeline completed successfully!")


# --------------------------------------------------
# 5. MAIN EXECUTION
# --------------------------------------------------

def main():

    df = extract_data()

    (
        transformed_df,
        source_rows,
        duplicates_removed,
        extreme_distance_threshold
    ) = transform_data(df)

    load_data(
        transformed_df,
        source_rows,
        duplicates_removed,
        extreme_distance_threshold
    )


if __name__ == "__main__":
    main()
