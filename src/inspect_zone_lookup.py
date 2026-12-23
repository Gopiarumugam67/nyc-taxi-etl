import pandas as pd
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent

LOOKUP_FILE = (
    PROJECT_DIR / "data" / "raw" / "taxi_zone_lookup.csv"
)

# Load the lookup dataset
zones = pd.read_csv(LOOKUP_FILE)

print("\n--- TAXI ZONE LOOKUP OVERVIEW ---")
print(f"Total rows: {len(zones):,}")
print(f"Total columns: {len(zones.columns)}")

print("\n--- COLUMN NAMES ---")
print(zones.columns.tolist())

print("\n--- FIRST 10 RECORDS ---")
print(zones.head(10).to_string(index=False))

print("\n--- DATA TYPES ---")
print(zones.dtypes)

print("\n--- MISSING VALUES ---")
print(zones.isnull().sum())

print("\n--- DUPLICATE LOCATION IDs ---")
print(zones["LocationID"].duplicated().sum())

print("\n--- UNIQUE LOCATION IDs ---")
print(zones["LocationID"].nunique())