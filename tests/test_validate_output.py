
import pandas as pd
import pytest

from src.validate_output import validate_outputs


def create_validation_data():
    """Create small processed and rejected datasets."""

    processed = pd.DataFrame({
        "quality_status": ["accepted", "flagged"],
        "tpep_pickup_datetime": pd.to_datetime([
            "2025-01-01 10:00:00",
            "2025-01-01 11:00:00"
        ]),
        "tpep_dropoff_datetime": pd.to_datetime([
            "2025-01-01 10:15:00",
            "2025-01-01 11:20:00"
        ])
    })

    rejected = pd.DataFrame({
        "quality_status": ["rejected"],
        "tpep_pickup_datetime": pd.to_datetime([
            "2025-01-01 12:00:00"
        ]),
        "tpep_dropoff_datetime": pd.to_datetime([
            "2025-01-01 11:50:00"
        ])
    })

    report = {
        "records_after_deduplication": 3
    }

    return processed, rejected, report


def test_valid_outputs_pass_validation():
    processed, rejected, report = create_validation_data()

    assert validate_outputs(processed, rejected, report) is True


def test_record_count_mismatch_fails():
    processed, rejected, report = create_validation_data()
    report["records_after_deduplication"] = 10

    with pytest.raises(AssertionError, match="Record count"):
        validate_outputs(processed, rejected, report)


def test_processed_data_cannot_contain_rejected_status():
    processed, rejected, report = create_validation_data()
    processed.loc[0, "quality_status"] = "rejected"

    with pytest.raises(AssertionError, match="Processed data"):
        validate_outputs(processed, rejected, report)


def test_rejected_data_must_have_rejected_status():
    processed, rejected, report = create_validation_data()
    rejected.loc[0, "quality_status"] = "accepted"

    with pytest.raises(AssertionError, match="Rejected data"):
        validate_outputs(processed, rejected, report)


def test_processed_data_cannot_have_invalid_timestamps():
    processed, rejected, report = create_validation_data()
    processed.loc[0, "tpep_dropoff_datetime"] = pd.Timestamp(
        "2025-01-01 09:50:00"
    )

    with pytest.raises(AssertionError, match="invalid timestamps"):
        validate_outputs(processed, rejected, report)


def test_all_rejected_records_must_have_invalid_timestamps():
    processed, rejected, report = create_validation_data()
    rejected.loc[0, "tpep_dropoff_datetime"] = pd.Timestamp(
        "2025-01-01 12:15:00"
    )

    with pytest.raises(AssertionError, match="rejected records"):
        validate_outputs(processed, rejected, report)
