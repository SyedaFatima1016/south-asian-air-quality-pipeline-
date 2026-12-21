from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]

INPUT_FILE = (
    PROJECT_ROOT / "data" / "processed"
    / "hourly_measurements_quality_checked.csv"
)

SENSOR_OUTPUT = (
    PROJECT_ROOT / "data" / "aggregated"
    / "daily_sensor_averages.csv"
)

CITY_OUTPUT = (
    PROJECT_ROOT / "data" / "aggregated"
    / "daily_city_averages.csv"
)


def parse_boolean(value):
    """Safely convert CSV boolean values into Python booleans."""
    if isinstance(value, bool):
        return value

    return str(value).strip().lower() in ("true", "1", "yes")


def main():

    print("\n========== DAILY AGGREGATION ==========")

    # Load quality-checked hourly measurements
    df = pd.read_csv(INPUT_FILE)

    print(f"\nHourly records loaded: {len(df)}")

    # Convert numeric columns
    df["value"] = pd.to_numeric(df["value"], errors="coerce")

    df["coverage_percent"] = pd.to_numeric(
        df["coverage_percent"], errors="coerce"
    )

    # Convert quality indicators
    df["is_low_coverage"] = df["is_low_coverage"].apply(parse_boolean)
    df["is_outlier_iqr"] = df["is_outlier_iqr"].apply(parse_boolean)

    # Extract local calendar date.
    # This preserves each city's local date instead of converting it to UTC.
    df["local_date"] = (
        df["datetime_from_local"].astype(str).str[:10]
    )

    # Remove rows with invalid dates or missing measurement values
    df = df.dropna(subset=["value"])
    df = df[
        pd.to_datetime(df["local_date"], errors="coerce").notna()
    ].copy()

    group_columns = [
        "city",
        "country",
        "pollutant",
        "unit",
        "sensor_id",
        "local_date"
    ]

    # -------------------------------------------------
    # 1. Aggregate all readings at sensor-day level
    # -------------------------------------------------

    sensor_daily = (
        df.groupby(group_columns)
        .agg(
            total_hourly_readings=("value", "count"),
            mean_all_readings=("value", "mean"),
            median_all_readings=("value", "median"),
            minimum_reading=("value", "min"),
            maximum_reading=("value", "max"),
            low_coverage_readings=("is_low_coverage", "sum"),
            potential_outliers=("is_outlier_iqr", "sum"),
            average_coverage_percent=("coverage_percent", "mean")
        )
        .reset_index()
    )

    # -------------------------------------------------
    # 2. Calculate daily averages using readings
    #    with at least 75% coverage
    # -------------------------------------------------

    eligible = df[~df["is_low_coverage"]].copy()

    eligible_daily = (
        eligible.groupby(group_columns)
        .agg(
            valid_coverage_readings=("value", "count"),
            daily_mean_valid_coverage=("value", "mean"),
            daily_median_valid_coverage=("value", "median")
        )
        .reset_index()
    )

    sensor_daily = sensor_daily.merge(
        eligible_daily,
        on=group_columns,
        how="left"
    )

    sensor_daily["valid_coverage_readings"] = (
        sensor_daily["valid_coverage_readings"]
        .fillna(0)
        .astype(int)
    )

    # -------------------------------------------------
    # 3. Save sensor-level daily averages
    # -------------------------------------------------

    sensor_daily.to_csv(SENSOR_OUTPUT, index=False)

    # -------------------------------------------------
    # 4. Calculate city-level daily averages
    #    Each contributing sensor gets equal weight
    # -------------------------------------------------

    city_eligible = sensor_daily[
        sensor_daily["valid_coverage_readings"] > 0
    ].copy()

    city_group_columns = [
        "city",
        "country",
        "pollutant",
        "unit",
        "local_date"
    ]

    city_daily = (
        city_eligible.groupby(city_group_columns)
        .agg(
            city_daily_mean=(
                "daily_mean_valid_coverage", "mean"
            ),
            city_daily_median=(
                "daily_mean_valid_coverage", "median"
            ),
            sensors_contributing=("sensor_id", "nunique"),
            total_valid_hourly_readings=(
                "valid_coverage_readings", "sum"
            ),
            total_hourly_readings=(
                "total_hourly_readings", "sum"
            ),
            low_coverage_readings=(
                "low_coverage_readings", "sum"
            ),
            potential_outliers=(
                "potential_outliers", "sum"
            ),
            average_sensor_coverage_percent=(
                "average_coverage_percent", "mean"
            )
        )
        .reset_index()
    )

    city_daily = city_daily.sort_values(
        ["city", "pollutant", "local_date"]
    )

    city_daily.to_csv(CITY_OUTPUT, index=False)

    # -------------------------------------------------
    # 5. Display summary
    # -------------------------------------------------

    print("\n========== DAILY AGGREGATION SUMMARY ==========")

    print(f"Hourly records used: {len(df)}")
    print(f"Sensor-day records: {len(sensor_daily)}")
    print(f"City-day records: {len(city_daily)}")

    print("\nDaily records by city:")
    print(city_daily.groupby("city").size())

    print("\nDaily records by pollutant:")
    print(city_daily.groupby("pollutant").size())

    print("\nSample city-level daily averages:")
    print(city_daily.head(10).to_string(index=False))

    print("\nSaved files:")
    print(SENSOR_OUTPUT)
    print(CITY_OUTPUT)

    print("\n========== DAILY AGGREGATION COMPLETED ==========")


if __name__ == "__main__":
    main()
