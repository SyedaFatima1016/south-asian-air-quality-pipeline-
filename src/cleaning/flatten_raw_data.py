
import json
import re
from pathlib import Path
from datetime import datetime, timezone

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[2]

RAW_DIR = PROJECT_ROOT / "data" / "raw" / "hours"

SENSOR_FILE = (
    PROJECT_ROOT / "data" / "reference" / "target_sensors.json"
)

PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"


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


def extract_sensor_id(file_path):

    match = re.search(r"sensor_(\d+)", file_path.name)

    if match:
        return int(match.group(1))

    return None


def extract_measurements(file_path, sensor_lookup):

    with open(file_path, "r", encoding="utf-8") as file:
        data = json.load(file)

    sensor_id = extract_sensor_id(file_path)

    sensor_metadata = sensor_lookup.get(sensor_id, {})

    city = sensor_metadata.get("city", file_path.parent.parent.name)
    pollutant = sensor_metadata.get(
        "pollutant", file_path.parent.name
    )

    records = data.get("results", [])

    flattened_records = []

    for record in records:

        period = record.get("period", {})
        datetime_from = period.get("datetimeFrom", {})
        datetime_to = period.get("datetimeTo", {})

        parameter = record.get("parameter", {})
        coverage = record.get("coverage", {})
        flag_info = record.get("flagInfo", {})

        flattened_records.append({

            "sensor_id": sensor_id,
            "location_id": sensor_metadata.get("location_id"),
            "location_name": sensor_metadata.get("location_name"),

            "city": city,
            "country": sensor_metadata.get("country"),
            "pollutant": pollutant,

            "value": record.get("value"),
            "unit": parameter.get("units"),

            "datetime_from_utc": datetime_from.get("utc"),
            "datetime_from_local": datetime_from.get("local"),

            "datetime_to_utc": datetime_to.get("utc"),
            "datetime_to_local": datetime_to.get("local"),

            "timezone": sensor_metadata.get("timezone"),

            "has_flags": flag_info.get("hasFlags"),

            "coverage_percent": coverage.get(
                "percentCoverage"
            ),

            "latitude": sensor_metadata.get("latitude"),
            "longitude": sensor_metadata.get("longitude"),

            "processed_at_utc": datetime.now(
                timezone.utc
            ).isoformat(),

            "source_file": file_path.name
        })

    return flattened_records


def main():

    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    sensor_lookup = load_sensor_metadata()

    all_records = []

    json_files = list(RAW_DIR.rglob("*.json"))

    print(f"Found {len(json_files)} raw JSON files.")
    print(f"Loaded metadata for {len(sensor_lookup)} sensors.")

    for file_path in json_files:

        print(f"\nProcessing: {file_path.name}")

        records = extract_measurements(
            file_path,
            sensor_lookup
        )

        all_records.extend(records)

        print(f"Extracted {len(records)} records.")

    if not all_records:

        print("No measurement records found.")
        return

    df = pd.DataFrame(all_records)

    csv_path = PROCESSED_DIR / "hourly_measurements.csv"
    parquet_path = PROCESSED_DIR / "hourly_measurements.parquet"

    df.to_csv(csv_path, index=False)
    df.to_parquet(parquet_path, index=False)

    print("\n========== TRANSFORMATION COMPLETED ==========")

    print(f"Total records: {len(df)}")
    print(f"Total columns: {len(df.columns)}")

    print("\nRecords by city:")
    print(df["city"].value_counts())

    print("\nMissing coordinates:")
    print(df[["latitude", "longitude"]].isnull().sum())

    print("\nFirst 5 rows:")
    print(df.head())

    print(f"\nCSV saved: {csv_path}")
    print(f"Parquet saved: {parquet_path}")


if __name__ == "__main__":
    main()
