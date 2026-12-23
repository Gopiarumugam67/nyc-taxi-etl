
import duckdb
from pathlib import Path


# --------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parent.parent

PROCESSED_FILE = (
    PROJECT_DIR
    / "data"
    / "processed"
    / "yellow_taxi_2025_01_processed.parquet"
)

LOOKUP_FILE = (
    PROJECT_DIR
    / "data"
    / "raw"
    / "taxi_zone_lookup.csv"
)

# Reporting period
START_DATE = "2025-01-01"
END_DATE = "2025-02-01"


# --------------------------------------------------
# 2. FILE VALIDATION
# --------------------------------------------------

if not PROCESSED_FILE.exists():
    raise FileNotFoundError(
        f"Processed dataset not found: {PROCESSED_FILE}"
    )

if not LOOKUP_FILE.exists():
    raise FileNotFoundError(
        f"Taxi zone lookup file not found: {LOOKUP_FILE}"
    )


# --------------------------------------------------
# 3. DUCKDB CONNECTION
# --------------------------------------------------

print("Connecting to DuckDB...")

connection = duckdb.connect(database=":memory:")

parquet_path = str(PROCESSED_FILE).replace("'", "''")
lookup_path = str(LOOKUP_FILE).replace("'", "''")


# Register Parquet data as a SQL view
connection.execute(
    f"""
    CREATE VIEW taxi_trips AS
    SELECT *
    FROM read_parquet('{parquet_path}')
    """
)

# Register taxi zone lookup as a SQL view
connection.execute(
    f"""
    CREATE VIEW taxi_zone_lookup AS
    SELECT *
    FROM read_csv_auto('{lookup_path}', header=true)
    """
)

print("DuckDB connection established.")
print("Source views registered successfully.")


try:

    # --------------------------------------------------
    # 4. OVERALL JANUARY BUSINESS METRICS
    # --------------------------------------------------

    result = connection.execute(
        """
        SELECT
            COUNT(*) AS total_trips,
            ROUND(AVG(trip_distance), 2) AS average_distance,
            ROUND(AVG(trip_duration_minutes), 2) AS average_duration,
            ROUND(SUM(total_amount), 2) AS total_revenue

        FROM taxi_trips

        WHERE pickup_date >= DATE '2025-01-01'
          AND pickup_date < DATE '2025-02-01'
        """
    ).fetchdf()

    print("\n===== JANUARY BUSINESS SUMMARY =====")

    for column in result.columns:
        print(f"{column}: {result[column].iloc[0]:,.2f}")


    # --------------------------------------------------
    # 5. DAILY TRIP ANALYTICS
    # --------------------------------------------------

    daily_analysis = connection.execute(
        """
        SELECT
            pickup_date AS trip_date,
            COUNT(*) AS total_trips,
            ROUND(SUM(total_amount), 2) AS daily_revenue,
            ROUND(AVG(trip_distance), 2) AS average_distance,
            ROUND(AVG(trip_duration_minutes), 2) AS average_duration

        FROM taxi_trips

        WHERE pickup_date >= DATE '2025-01-01'
          AND pickup_date < DATE '2025-02-01'

        GROUP BY pickup_date

        ORDER BY pickup_date
        """
    ).fetchdf()

    print("\n===== DAILY TRIP ANALYSIS =====")
    print(daily_analysis.to_string(index=False))


    # --------------------------------------------------
    # 6. MONTHLY BUSINESS ANALYSIS USING CTE
    # --------------------------------------------------

    monthly_analysis = connection.execute(
        """
        WITH daily_metrics AS (

            SELECT
                pickup_date AS trip_date,
                COUNT(*) AS total_trips,
                ROUND(SUM(total_amount), 2) AS daily_revenue,
                ROUND(AVG(trip_distance), 2) AS average_distance

            FROM taxi_trips

            WHERE pickup_date >= DATE '2025-01-01'
              AND pickup_date < DATE '2025-02-01'

            GROUP BY pickup_date
        )

        SELECT
            trip_date,
            total_trips,
            daily_revenue,
            average_distance,

            RANK() OVER (
                ORDER BY total_trips DESC
            ) AS trip_rank,

            RANK() OVER (
                ORDER BY daily_revenue DESC
            ) AS revenue_rank

        FROM daily_metrics

        ORDER BY trip_date
        """
    ).fetchdf()

    print("\n===== MONTHLY BUSINESS ANALYSIS =====")
    print(monthly_analysis.to_string(index=False))


    # --------------------------------------------------
    # 7. DATA QUALITY DISTRIBUTION
    # --------------------------------------------------

    quality_analysis = connection.execute(
        """
        SELECT
            quality_status,
            COUNT(*) AS total_records,

            ROUND(
                COUNT(*) * 100.0
                / SUM(COUNT(*)) OVER (),
                2
            ) AS percentage

        FROM taxi_trips

        WHERE pickup_date >= DATE '2025-01-01'
          AND pickup_date < DATE '2025-02-01'

        GROUP BY quality_status

        ORDER BY total_records DESC
        """
    ).fetchdf()

    print("\n===== DATA QUALITY DISTRIBUTION =====")
    print(quality_analysis.to_string(index=False))


    # --------------------------------------------------
    # 8. TAXI ZONE LOOKUP JOIN VALIDATION
    # --------------------------------------------------

    print("\n===== TAXI ZONE LOOKUP JOIN VALIDATION =====")

    join_result = connection.execute(
        """
        SELECT
            COUNT(*) AS total_trips,

            COUNT(p.LocationID) AS mapped_pickup_trips,

            COUNT(d.LocationID) AS mapped_dropoff_trips,

            COUNT(*) - COUNT(p.LocationID) AS unmatched_pickups,

            COUNT(*) - COUNT(d.LocationID) AS unmatched_dropoffs

        FROM taxi_trips t

        LEFT JOIN taxi_zone_lookup p
            ON t.PULocationID = p.LocationID

        LEFT JOIN taxi_zone_lookup d
            ON t.DOLocationID = d.LocationID

        WHERE t.pickup_date >= DATE '2025-01-01'
          AND t.pickup_date < DATE '2025-02-01'
        """
    ).fetchone()

    print(f"Total trips: {join_result[0]:,}")
    print(f"Mapped pickup trips: {join_result[1]:,}")
    print(f"Mapped drop-off trips: {join_result[2]:,}")
    print(f"Unmatched pickups: {join_result[3]:,}")
    print(f"Unmatched drop-offs: {join_result[4]:,}")


    # --------------------------------------------------
    # 9. TOP 10 PICKUP ZONES
    # --------------------------------------------------

    print("\n===== TOP 10 PICKUP ZONES =====")

    pickup_results = connection.execute(
        """
        SELECT
            p.Borough,
            p.Zone,

            COUNT(*) AS total_pickups,

            ROUND(SUM(t.total_amount), 2) AS total_revenue,

            ROUND(AVG(t.trip_distance), 2) AS average_distance

        FROM taxi_trips t

        LEFT JOIN taxi_zone_lookup p
            ON t.PULocationID = p.LocationID

        WHERE t.pickup_date >= DATE '2025-01-01'
          AND t.pickup_date < DATE '2025-02-01'

        GROUP BY
            p.Borough,
            p.Zone

        ORDER BY total_pickups DESC

        LIMIT 10
        """
    ).fetchdf()

    print(pickup_results.to_string(index=False))


    # --------------------------------------------------
    # 10. TOP 10 PICKUP-DROP-OFF ROUTES
    # --------------------------------------------------

    print("\n===== TOP 10 TAXI ROUTES =====")

    route_results = connection.execute(
        """
        SELECT
            p.Borough AS pickup_borough,
            p.Zone AS pickup_zone,

            d.Borough AS dropoff_borough,
            d.Zone AS dropoff_zone,

            COUNT(*) AS total_trips,

            ROUND(AVG(t.trip_distance), 2) AS average_distance,

            ROUND(SUM(t.total_amount), 2) AS total_revenue

        FROM taxi_trips t

        LEFT JOIN taxi_zone_lookup p
            ON t.PULocationID = p.LocationID

        LEFT JOIN taxi_zone_lookup d
            ON t.DOLocationID = d.LocationID

        WHERE t.pickup_date >= DATE '2025-01-01'
          AND t.pickup_date < DATE '2025-02-01'

        GROUP BY
            p.Borough,
            p.Zone,
            d.Borough,
            d.Zone

        ORDER BY total_trips DESC

        LIMIT 10
        """
    ).fetchdf()

    print(route_results.to_string(index=False))


finally:

    # --------------------------------------------------
    # 11. CLOSE DATABASE CONNECTION
    # --------------------------------------------------

    connection.close()

    print("\nDuckDB connection closed.")
    print("SQL analysis completed successfully.")
