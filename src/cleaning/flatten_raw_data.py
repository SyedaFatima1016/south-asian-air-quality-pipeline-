import json
import re
from pathlib import Path
from datetime import datetime, timezone
import pandas as pd

# ==========================================
# PROJECT PATHS
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

RAW_DIR = PROJECT_ROOT / "data" / "raw" / "hours"

SENSOR_FILE = (
    PROJECT_ROOT / "data" / "reference" / "target_sensors.json"
)

PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"

# ==========================================
# LOAD SENSOR METADATA
# ==========================================

def load_sensor_metadata():

    with open(SENSOR_FILE, "r", encoding="utf-8") as file:
        data = json.load(file)

    sensors = data.get("sensors", [])

    sensor_lookup = {}

    for sensor in sensors:

        sensor_id = sensor.get("sensor_id")

        if sensor_id is not None:
            sensor_lookup[sensor_id] = sensor

    return sensor_lookup


# ==========================================
# EXTRACT SENSOR ID FROM FILE NAME
# ==========================================

def extract_sensor_id(file_path):

    match = re.search(r"sensor_(\d+)", file_path.name)

    if match:
        return int(match.group(1))

    return None


# ==========================================
# EXTRACT AND FLATTEN MEASUREMENTS
# ==========================================

def extract_measurements(file_path, sensor_lookup):

    with open(file_path, "r", encoding="utf-8") as file:
        data = json.load(file)

    sensor_id = extract_sensor_id(file_path)

    sensor_metadata = sensor_lookup.get(sensor_id, {})

    records = data.get("results", [])

    flattened_records = []

    source_file = str(
        file_path.relative_to(PROJECT_ROOT)
    )

    for record in records:

        period = record.get("period") or {}

        datetime_from = period.get("datetimeFrom") or {}
        datetime_to = period.get("datetimeTo") or {}

        parameter = record.get("parameter") or {}
        coverage = record.get("coverage") or {}
        flag_info = record.get("flagInfo") or {}

        flattened_records.append({

            # Sensor identification
            "sensor_id": sensor_id,
            "sensor_name": sensor_metadata.get("sensor_name"),
            "location_id": sensor_metadata.get("location_id"),
            "location_name": sensor_metadata.get("location_name"),

            # Geographic information
            "city": sensor_metadata.get("city"),
            "country": sensor_metadata.get("country"),
            "latitude": sensor_metadata.get("latitude"),
            "longitude": sensor_metadata.get("longitude"),
            "timezone": sensor_metadata.get("timezone"),

            # Pollutant information
            "pollutant": sensor_metadata.get("pollutant"),
            "value": record.get("value"),
            "unit": parameter.get("units"),

            # UTC timestamps
            "datetime_from_utc": datetime_from.get("utc"),
            "datetime_to_utc": datetime_to.get("utc"),

            # Local timestamps
            "datetime_from_local": datetime_from.get("local"),
            "datetime_to_local": datetime_to.get("local"),

            # Data quality information
            "has_flags": flag_info.get("hasFlags"),
            "coverage_percent": coverage.get(
                "percentCoverage"
            ),

            # Processing information
            "processed_at_utc": datetime.now(
                timezone.utc
            ).isoformat(),

            "source_file": source_file
        })

    return flattened_records


# ==========================================
# MAIN TRANSFORMATION
# ==========================================

def main():

    PROCESSED_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    sensor_lookup = load_sensor_metadata()

    all_records = []

    json_files = sorted(RAW_DIR.rglob("*.json"))

    print("\n========== RAW DATA TRANSFORMATION ==========")

    print(f"Raw JSON files found: {len(json_files)}")
    print(f"Sensor metadata loaded: {len(sensor_lookup)}")

    successful_files = 0
    empty_files = 0
    failed_files = []

    for file_path in json_files:

        print(f"\nProcessing: {file_path.name}")

        try:

            records = extract_measurements(
                file_path,
                sensor_lookup
            )

            all_records.extend(records)

            successful_files += 1

            if not records:
                empty_files += 1

            print(f"Extracted records: {len(records)}")

        except Exception as error:

            print(f"ERROR processing {file_path}: {error}")

            failed_files.append({
                "file": str(file_path),
                "error": str(error)
            })

    if not all_records:

        print("\nNo measurement records found.")
        return

    # Convert all records into one DataFrame.
    df = pd.DataFrame(all_records)

    # Ensure numeric fields have numeric data types.
    df["value"] = pd.to_numeric(
        df["value"],
        errors="coerce"
    )

    df["coverage_percent"] = pd.to_numeric(
        df["coverage_percent"],
        errors="coerce"
    )

    # Save the combined dataset.
    csv_path = PROCESSED_DIR / "hourly_measurements.csv"

    parquet_path = (
        PROCESSED_DIR / "hourly_measurements.parquet"
    )

    df.to_csv(csv_path, index=False)

    df.to_parquet(
        parquet_path,
        index=False
    )

    # ==========================================
    # TRANSFORMATION SUMMARY
    # ==========================================

    print("\n========== TRANSFORMATION SUMMARY ==========")

    print(f"JSON files found: {len(json_files)}")
    print(f"Files processed successfully: {successful_files}")
    print(f"Empty JSON files: {empty_files}")
    print(f"Failed files: {len(failed_files)}")

    print(f"\nTotal measurement records: {len(df)}")
    print(f"Total columns: {len(df.columns)}")

    print("\nRecords by city:")
    print(df["city"].value_counts(dropna=False))

    print("\nRecords by pollutant:")
    print(df["pollutant"].value_counts(dropna=False))

    print("\nRecords by country:")
    print(df["country"].value_counts(dropna=False))

    print("\nUnique sensors:")
    print(df["sensor_id"].nunique())

    print("\nMissing values:")
    print(df.isnull().sum())

    print("\nTimestamp range:")

    print(
        "Earliest:",
        df["datetime_from_utc"].min()
    )

    print(
        "Latest:",
        df["datetime_from_utc"].max()
    )

    print("\nFirst five records:")
    print(df.head().to_string(index=False))

    if failed_files:

        print("\nFailed files:")

        for item in failed_files:
            print(item)

    print(f"\nCSV saved: {csv_path}")
    print(f"Parquet saved: {parquet_path}")

    print("\n========== TRANSFORMATION COMPLETED ==========")


if __name__ == "__main__":
    main()
