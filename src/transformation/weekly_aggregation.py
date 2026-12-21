from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]

INPUT_FILE = (
    PROJECT_ROOT / "data" / "aggregated" / "daily_city_averages.csv"
)

OUTPUT_FILE = (
    PROJECT_ROOT / "data" / "aggregated"/ "weekly_city_averages.csv"
)


def main():

    print("\n========== WEEKLY AGGREGATION ==========")

    df = pd.read_csv(INPUT_FILE)

    print(f"\nDaily records loaded: {len(df)}")

    # Convert date column
    df["local_date"] = pd.to_datetime(
        df["local_date"],
        errors="coerce"
    )

    df = df.dropna(subset=["local_date", "city_daily_mean"])

    # Determine Monday of each calendar week
    df["week_start"] = (
        df["local_date"]
        - pd.to_timedelta(df["local_date"].dt.day_of_week, unit="D")
    )

    df["week_end"] = df["week_start"] + pd.Timedelta(days=6)

    # Group by city, pollutant, and week
    group_columns = [
        "city",
        "country",
        "pollutant",
        "unit",
        "week_start",
        "week_end"
    ]

    weekly = (
        df.groupby(group_columns)
        .agg(
            weekly_mean=("city_daily_mean", "mean"),
            weekly_median=("city_daily_mean", "median"),
            minimum_daily_mean=("city_daily_mean", "min"),
            maximum_daily_mean=("city_daily_mean", "max"),
            days_available=("local_date", "nunique"),
            average_sensors_contributing=(
                "sensors_contributing", "mean"
            ),
            total_valid_hourly_readings=(
                "total_valid_hourly_readings", "sum"
            ),
            total_hourly_readings=(
                "total_hourly_readings", "sum"
            ),
            low_coverage_readings=(
                "low_coverage_readings", "sum"
            ),
            potential_outliers=(
                "potential_outliers", "sum"
            )
        )
        .reset_index()
    )

    # Sort results
    weekly = weekly.sort_values(
        ["city", "pollutant", "week_start"]
    )

    # Save results
    weekly.to_csv(OUTPUT_FILE, index=False)

    print("\n========== WEEKLY AGGREGATION SUMMARY ==========")

    print(f"Weekly records generated: {len(weekly)}")

    print("\nWeekly records by city:")
    print(weekly.groupby("city").size())

    print("\nWeekly records by pollutant:")
    print(weekly.groupby("pollutant").size())

    print("\nAvailable days per weekly record:")
    print(weekly["days_available"].value_counts().sort_index())

    print("\nSample weekly averages:")
    print(weekly.head(15).to_string(index=False))

    print("\nSaved file:")
    print(OUTPUT_FILE)

    print("\n========== WEEKLY AGGREGATION COMPLETED ==========")


if __name__ == "__main__":
    main()
