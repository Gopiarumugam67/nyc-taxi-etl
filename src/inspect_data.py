import pandas as pd

file_path = "data/raw/yellow_tripdata_2025-01.parquet"

df = pd.read_parquet(file_path)

print("\n===== DATASET OVERVIEW =====")
print("Total rows:", len(df))
print("Total columns:", len(df.columns))

print("\n===== FIRST 5 RECORDS =====")
print(df.head())

print("\n===== COLUMN DATA TYPES =====")
print(df.dtypes)

print("\n===== MISSING VALUES =====")
print(df.isnull().sum())

print("\n===== DUPLICATE RECORDS =====")
print("Duplicate rows:", df.duplicated().sum())

print("\n===== DATASET STATISTICS =====")
print(df.describe())

print("\n===== DEEP DATA PROFILING =====")

# 1. Missing value patterns
optional_columns = [
    "passenger_count",
    "RatecodeID",
    "store_and_fwd_flag",
    "congestion_surcharge",
    "Airport_fee"
]

print("\nMissing values occurring together:")
print(
    df[optional_columns]
    .isna()
    .all(axis=1)
    .sum()
)

# 2. Unique categorical values
categorical_columns = [
    "VendorID",
    "RatecodeID",
    "payment_type",
    "store_and_fwd_flag"
]

for column in categorical_columns:
    print(f"\nUnique values in {column}:")
    print(sorted(df[column].dropna().unique().tolist()))

# 3. Invalid trip dates
invalid_dates = (
    df["tpep_dropoff_datetime"]
    < df["tpep_pickup_datetime"]
).sum()

print("\nDrop-off before pickup:", invalid_dates)

# 4. Invalid trip distances
print(
    "\nZero or negative trip distances:",
    (df["trip_distance"] <= 0).sum()
)

# 5. Negative financial values
financial_columns = [
    "fare_amount",
    "tip_amount",
    "tolls_amount",
    "total_amount",
    "cbd_congestion_fee"
]

for column in financial_columns:
    print(
        f"\nNegative {column}:",
        (df[column] < 0).sum()
    )

# 6. Passenger count
print(
    "\nPassenger count distribution:"
)
print(df["passenger_count"].value_counts(dropna=False).sort_index())

# 7. Trip distance summary
print("\nTrip distance summary:")
print(df["trip_distance"].describe())

print("\n===== ANOMALY INVESTIGATION =====")

# 1. Trip distance distribution
print("\nTrip distance percentiles:")
print(
    df["trip_distance"].quantile(
        [0.50, 0.90, 0.95, 0.99, 0.999, 0.9999]
    )
)

print("\n10 largest trip distances:")
print(
    df.nlargest(10, "trip_distance")[
        ["tpep_pickup_datetime", "tpep_dropoff_datetime",
         "trip_distance", "fare_amount", "total_amount"]
    ]
)

# 2. Negative fare examples
print("\nSample negative fare records:")
print(
    df.loc[
        df["fare_amount"] < 0,
        ["fare_amount", "tip_amount", "total_amount",
         "payment_type"]
    ].head(10)
)

# 3. Passenger count anomalies
print("\nPassenger count equal to zero:")
print((df["passenger_count"] == 0).sum())

print("\nPassenger count above six:")
print((df["passenger_count"] > 6).sum())

# 4. Invalid timestamp examples
print("\nSample invalid timestamp records:")
print(
    df.loc[
        df["tpep_dropoff_datetime"]
        < df["tpep_pickup_datetime"],
        ["tpep_pickup_datetime", "tpep_dropoff_datetime"]
    ].head(10)
)

# 5. Date range
print("\nPickup date range:")
print(df["tpep_pickup_datetime"].min())
print(df["tpep_pickup_datetime"].max())

print("\nDrop-off date range:")
print(df["tpep_dropoff_datetime"].min())
print(df["tpep_dropoff_datetime"].max())

# 6. Payment type distribution
print("\nPayment type distribution:")
print(df["payment_type"].value_counts().sort_index())