
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[2]

CSV_FILE = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "hourly_measurements.csv"
)


def main():

    print("\n========== DATA VALIDATION ==========")

    df = pd.read_csv(CSV_FILE)

    print(f"\nTotal records: {len(df)}")
    print(f"Total columns: {len(df.columns)}")

    # 1. Check missing values
    print("\n1. MISSING VALUES")

    missing = df.isnull().sum()

    print(missing[missing > 0])

    # 2. Check duplicate measurements
    print("\n2. DUPLICATE MEASUREMENTS")

    duplicate_count = df.duplicated(
        subset=[
            "sensor_id",
            "pollutant",
            "datetime_from_utc"
        ]
    ).sum()

    print(f"Duplicate records: {duplicate_count}")

    # 3. Check negative readings
    print("\n3. NEGATIVE READINGS")

    negative_count = (df["value"] < 0).sum()

    print(f"Negative readings: {negative_count}")

    # 4. Check invalid timestamps
    print("\n4. INVALID TIMESTAMPS")

    timestamps = pd.to_datetime(
        df["datetime_from_utc"],
        errors="coerce",
        utc=True
    )

    invalid_timestamps = timestamps.isna().sum()

    print(f"Invalid timestamps: {invalid_timestamps}")

    # 5. Check quality flags
    print("\n5. QUALITY FLAGS")

    flagged_count = (
        df["has_flags"].fillna(False).astype(bool)
    ).sum()

    print(f"Flagged records: {flagged_count}")

    # 6. Check missing coordinates
    print("\n6. MISSING COORDINATES")

    missing_coordinates = df[
        ["latitude", "longitude"]
    ].isnull().any(axis=1).sum()

    print(f"Records with missing coordinates: {missing_coordinates}")

    # 7. Check date range
    print("\n7. TIMESTAMP RANGE")

    print(f"Earliest: {timestamps.min()}")
    print(f"Latest: {timestamps.max()}")

    # 8. Basic statistics
    print("\n8. PM2.5 STATISTICS")

    print(df["value"].describe())

    print("\n========== VALIDATION COMPLETED ==========")


if __name__ == "__main__":
    main()
