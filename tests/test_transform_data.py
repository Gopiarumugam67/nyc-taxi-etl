import pandas as pd
import pytest

from src.transform_data import transform_data


def create_sample_data():
    """Create a small dataset for testing ETL transformations."""

    return pd.DataFrame({
        "VendorID": [1, 2, 1, 2],
        "tpep_pickup_datetime": pd.to_datetime([
            "2025-01-01 10:00:00",
            "2025-01-01 11:00:00",
            "2025-01-01 12:00:00",
            "2025-01-01 13:00:00"
        ]),
        "tpep_dropoff_datetime": pd.to_datetime([
            "2025-01-01 10:15:00",
            "2025-01-01 11:20:00",
            "2025-01-01 12:10:00",
            "2025-01-01 12:50:00"
        ]),
        "passenger_count": [1, 2, 1, 1],
        "trip_distance": [2.5, 3.0, 0.0, 4.0],
        "RatecodeID": [1, 1, 1, 1],
        "store_and_fwd_flag": ["N", "N", "N", "N"],
        "PULocationID": [100, 101, 102, 103],
        "DOLocationID": [110, 111, 112, 113],
        "payment_type": [1, 1, 2, 1],
        "fare_amount": [15.0, 20.0, 10.0, 25.0],
        "extra": [0.0, 0.0, 0.0, 0.0],
        "mta_tax": [0.5, 0.5, 0.5, 0.5],
        "tip_amount": [2.0, 3.0, 0.0, 4.0],
        "tolls_amount": [0.0, 0.0, 0.0, 0.0],
        "improvement_surcharge": [1.0, 1.0, 1.0, 1.0],
        "total_amount": [18.5, 24.5, 11.5, 30.5],
        "congestion_surcharge": [2.5, 2.5, 2.5, 2.5],
        "Airport_fee": [0.0, 0.0, 0.0, 0.0],
        "cbd_congestion_fee": [0.0, 0.0, 0.0, 0.0]
    })


def test_transform_data_creates_expected_columns():
    df = create_sample_data()

    result, _, _, _ = transform_data(df)

    assert "trip_duration_minutes" in result.columns
    assert "pickup_date" in result.columns
    assert "quality_status" in result.columns


def test_transform_data_calculates_trip_duration():
    df = create_sample_data()

    result, _, _, _ = transform_data(df)

    assert result.loc[0, "trip_duration_minutes"] == 15.0


def test_transform_data_flags_nonpositive_distance():
    df = create_sample_data()

    result, _, _, _ = transform_data(df)

    assert result.loc[2, "flag_nonpositive_distance"]


def test_transform_data_rejects_invalid_timestamp():
    df = create_sample_data()
    df.loc[3, "tpep_dropoff_datetime"] = pd.Timestamp(
        "2025-01-01 12:55:00"
    )

    result, _, _, _ = transform_data(df)

    assert result.loc[3, "reject_invalid_timestamp"]
    assert result.loc[3, "quality_status"] == "rejected"


def test_transform_data_removes_duplicate_records():
    df = create_sample_data()
    df = pd.concat([df, df.iloc[[0]]], ignore_index=True)

    result, source_rows, duplicates_removed, _ = transform_data(df)

    assert source_rows == 5
    assert duplicates_removed == 1
    assert len(result) == 4


def test_transform_data_flags_negative_financial_values():
    df = create_sample_data()
    df.loc[1, "fare_amount"] = -10.0

    result, _, _, _ = transform_data(df)

    assert result.loc[1, "flag_negative_financial_value"]
    assert result.loc[1, "quality_status"] == "flagged"


def test_transform_data_preserves_missing_optional_values():
    df = create_sample_data()
    df.loc[1, "RatecodeID"] = float("nan")

    result, _, _, _ = transform_data(df)

    assert pd.isna(result.loc[1, "RatecodeID"])
    assert result.loc[1, "flag_missing_optional_fields"]
    assert result.loc[1, "quality_status"] == "flagged"



def test_transform_data_flags_extreme_distance():
    df = create_sample_data()
    df.loc[1, "trip_distance"] = 1000.0

    result, _, _, threshold = transform_data(df)

    assert 1000.0 > threshold
    assert result.loc[1, "flag_extreme_distance"]
    assert result.loc[1, "quality_status"] == "flagged"



@pytest.mark.parametrize("passenger_count", [0, 7])
def test_transform_data_flags_unusual_passenger_count(passenger_count):
    df = create_sample_data()
    df.loc[1, "passenger_count"] = passenger_count

    result, _, _, _ = transform_data(df)

    assert result.loc[1, "flag_unusual_passenger_count"]
    assert result.loc[1, "quality_status"] == "flagged"


def test_transform_data_supports_multiple_quality_flags():
    df = create_sample_data()

    # Introduce two independent quality issues.
    df.loc[2, "trip_distance"] = 0.0
    df.loc[2, "fare_amount"] = -10.0

    result, _, _, _ = transform_data(df)

    assert result.loc[2, "flag_nonpositive_distance"]
    assert result.loc[2, "flag_negative_financial_value"]
    assert result.loc[2, "quality_status"] == "flagged"
