
import json
from pathlib import Path

import pandas as pd


# ==========================================
# PROJECT PATHS
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

CSV_FILE = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "hourly_measurements.csv"
)

OUTPUT_DIR = PROJECT_ROOT / "data" / "processed"

OUTLIER_FILE = OUTPUT_DIR / "outlier_records.csv"

REPORT_FILE = OUTPUT_DIR / "validation_report.json"


# ==========================================
# HELPER FUNCTIONS
# ==========================================

def parse_boolean(value):

    if pd.isna(value):
        return False

    if isinstance(value, bool):
        return value

    return str(value).strip().lower() in {
        "true", "1", "yes"
    }


def detect_outliers(df):

    outlier_frames = []

    for pollutant, group in df.groupby("pollutant"):

        values = group["value"].dropna()

        if len(values) < 4:
            continue

        q1 = values.quantile(0.25)
        q3 = values.quantile(0.75)

        iqr = q3 - q1

        lower_bound = q1 - (1.5 * iqr)
        upper_bound = q3 + (1.5 * iqr)

        mask = (
            (group["value"] < lower_bound)
            | (group["value"] > upper_bound)
        )

        outliers = group.loc[mask].copy()

        if not outliers.empty:

            outliers["outlier_lower_bound"] = lower_bound
            outliers["outlier_upper_bound"] = upper_bound

            outlier_frames.append(outliers)

    if outlier_frames:
        return pd.concat(outlier_frames, ignore_index=True)

    return pd.DataFrame(columns=list(df.columns))


# ==========================================
# MAIN VALIDATION
# ==========================================

def main():

    print("\n========== DATA VALIDATION ==========")

    if not CSV_FILE.exists():

        print(f"Dataset not found: {CSV_FILE}")
        return

    df = pd.read_csv(CSV_FILE)

    print(f"\nTotal records: {len(df)}")
    print(f"Total columns: {len(df.columns)}")

    report = {}

    # ======================================
    # 1. MISSING VALUES
    # ======================================

    print("\n1. MISSING VALUES")

    missing = df.isnull().sum()

    missing = missing[missing > 0]

    if missing.empty:
        print("No missing values found.")
    else:
        print(missing.to_string())

    report["missing_values"] = {
        column: int(count)
        for column, count in missing.items()
    }

    # ======================================
    # 2. DUPLICATE MEASUREMENTS
    # ======================================

    print("\n2. DUPLICATE MEASUREMENTS")

    duplicate_columns = [
        "sensor_id",
        "pollutant",
        "datetime_from_utc"
    ]

    duplicates = df.duplicated(
        subset=duplicate_columns,
        keep="first"
    )

    duplicate_count = int(duplicates.sum())

    print(f"Duplicate records: {duplicate_count}")

    report["duplicate_records"] = duplicate_count

    # ======================================
    # 3. NUMERIC VALUE VALIDATION
    # ======================================

    print("\n3. NUMERIC VALUE VALIDATION")

    df["value"] = pd.to_numeric(
        df["value"],
        errors="coerce"
    )

    invalid_values = int(df["value"].isna().sum())

    negative_count = int(
        (df["value"] < 0).sum()
    )

    zero_count = int(
        (df["value"] == 0).sum()
    )

    print(f"Invalid or missing numeric values: {invalid_values}")
    print(f"Negative readings: {negative_count}")
    print(f"Zero readings: {zero_count}")

    report["invalid_numeric_values"] = invalid_values
    report["negative_readings"] = negative_count
    report["zero_readings"] = zero_count

    # ======================================
    # 4. TIMESTAMP VALIDATION
    # ======================================

    print("\n4. TIMESTAMP VALIDATION")

    timestamps = pd.to_datetime(
        df["datetime_from_utc"],
        errors="coerce",
        utc=True
    )

    invalid_timestamps = int(timestamps.isna().sum())

    print(f"Invalid timestamps: {invalid_timestamps}")

    report["invalid_timestamps"] = invalid_timestamps

    # ======================================
    # 5. HOURLY INTERVAL VALIDATION
    # ======================================

    print("\n5. HOURLY INTERVAL VALIDATION")

    timestamp_data = pd.DataFrame({
        "sensor_id": df["sensor_id"],
        "timestamp": timestamps
    }).dropna()

    timestamp_data = timestamp_data.sort_values(
        ["sensor_id", "timestamp"]
    )

    timestamp_data["time_difference"] = (
        timestamp_data
        .groupby("sensor_id")["timestamp"]
        .diff()
    )

    gaps = timestamp_data[
        timestamp_data["time_difference"]
        > pd.Timedelta(hours=1)
    ]

    irregular_intervals = timestamp_data[
        timestamp_data["time_difference"]
        != pd.Timedelta(hours=1)
    ]

    gap_count = len(gaps)
    irregular_count = len(irregular_intervals)

    print(f"Intervals with gaps over one hour: {gap_count}")
    print(f"Non-hourly intervals (excluding first readings): {irregular_count}")

    report["hourly_gaps"] = int(gap_count)
    report["irregular_intervals"] = int(irregular_count)

    # ======================================
    # 6. QUALITY FLAGS
    # ======================================

    print("\n6. QUALITY FLAGS")

    flagged = df["has_flags"].map(parse_boolean)

    flagged_count = int(flagged.sum())

    print(f"Flagged records: {flagged_count}")

    report["flagged_records"] = flagged_count

    # ======================================
    # 7. COVERAGE VALIDATION
    # ======================================

    print("\n7. COVERAGE VALIDATION")

    df["coverage_percent"] = pd.to_numeric(
        df["coverage_percent"],
        errors="coerce"
    )

    low_coverage = (
        df["coverage_percent"].notna()
        & (df["coverage_percent"] < 75)
    )

    invalid_coverage = (
        df["coverage_percent"].notna()
        & (
            (df["coverage_percent"] < 0)
            | (df["coverage_percent"] > 100)
        )
    )

    low_coverage_count = int(low_coverage.sum())
    invalid_coverage_count = int(invalid_coverage.sum())

    print(f"Records with coverage below 75%: {low_coverage_count}")
    print(f"Records with invalid coverage: {invalid_coverage_count}")

    if df["coverage_percent"].notna().any():

        print(
            "Average coverage:",
            round(df["coverage_percent"].mean(), 2),
            "%"
        )

    report["low_coverage_records"] = low_coverage_count
    report["invalid_coverage_records"] = invalid_coverage_count

    # ======================================
    # 8. COORDINATE VALIDATION
    # ======================================

    print("\n8. COORDINATE VALIDATION")

    df["latitude"] = pd.to_numeric(
        df["latitude"],
        errors="coerce"
    )

    df["longitude"] = pd.to_numeric(
        df["longitude"],
        errors="coerce"
    )

    missing_coordinates = int(
        df[["latitude", "longitude"]]
        .isna()
        .any(axis=1)
        .sum()
    )

    invalid_coordinates = int(
        (
            ~df["latitude"].between(-90, 90)
            | ~df["longitude"].between(-180, 180)
        ).sum()
    )

    print(f"Missing coordinates: {missing_coordinates}")
    print(f"Invalid coordinates: {invalid_coordinates}")

    report["missing_coordinates"] = missing_coordinates
    report["invalid_coordinates"] = invalid_coordinates

    # ======================================
    # 9. OUTLIER DETECTION
    # ======================================

    print("\n9. OUTLIER DETECTION")

    outliers = detect_outliers(df)

    outlier_count = len(outliers)

    print(f"Potential outliers detected: {outlier_count}")

    if outlier_count > 0:

        print("\nOutliers by pollutant:")

        print(
            outliers["pollutant"]
            .value_counts()
            .to_string()
        )

        outliers.to_csv(
            OUTLIER_FILE,
            index=False
        )

        print(f"\nOutlier records saved: {OUTLIER_FILE}")

    report["potential_outliers"] = int(outlier_count)

    # ======================================
    # 10. TIMESTAMP RANGE
    # ======================================

    print("\n10. TIMESTAMP RANGE")

    print(f"Earliest: {timestamps.min()}")
    print(f"Latest: {timestamps.max()}")

    report["earliest_timestamp"] = (
        str(timestamps.min())
        if timestamps.notna().any()
        else None
    )

    report["latest_timestamp"] = (
        str(timestamps.max())
        if timestamps.notna().any()
        else None
    )

    # ======================================
    # 11. CITY AND POLLUTANT DISTRIBUTION
    # ======================================

    print("\n11. RECORDS BY CITY")

    print(
        df["city"]
        .value_counts(dropna=False)
        .to_string()
    )

    print("\n12. RECORDS BY POLLUTANT")

    print(
        df["pollutant"]
        .value_counts(dropna=False)
        .to_string()
    )

    print("\n13. UNIQUE SENSORS")

    print(df.groupby("city")["sensor_id"].nunique().to_string())

    # ======================================
    # 14. POLLUTANT STATISTICS
    # ======================================

    print("\n14. POLLUTANT STATISTICS")

    statistics = df.groupby("pollutant")["value"].agg(
        ["count", "mean", "median", "min", "max", "std"]
    )

    print(statistics.round(2).to_string())

    # ======================================
    # SAVE VALIDATION REPORT
    # ======================================

    report["total_records"] = int(len(df))
    report["total_sensors"] = int(df["sensor_id"].nunique())
    report["total_cities"] = int(df["city"].nunique())

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    with open(REPORT_FILE, "w", encoding="utf-8") as file:

        json.dump(
            report,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\n========== VALIDATION COMPLETED ==========")

    print(f"Validation report saved: {REPORT_FILE}")


if __name__ == "__main__":
    main()
