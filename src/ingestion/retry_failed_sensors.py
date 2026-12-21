import json
from pathlib import Path
from datetime import datetime, timezone, timedelta
from src.ingestion.openaq_client import OpenAQClient

INVENTORY_FILE = Path("data/reference/target_sensors.json")
RECENT_FILE = Path("data/reference/recent_sensors.json")

FAILED_SENSOR_IDS = {
    15530269, 15677432, 15995177, 16063808,
    7466369, 10815168, 11077538, 11157401,
    23747, 7466370, 10815113, 11077530,
    11157382, 13368464, 13369654, 13370571,
    13377694, 13378900, 13379213
}

RECENT_DAYS = 7

def parse_datetime(value):

    if not value:
        return None

    try:
        return datetime.fromisoformat(
            value.replace("Z", "+00:00")
        )

    except (ValueError, TypeError):
        return None

def main():

    with open(INVENTORY_FILE, "r", encoding="utf-8") as file:
        inventory = json.load(file)

    with open(RECENT_FILE, "r", encoding="utf-8") as file:
        recent_data = json.load(file)

    all_sensors = inventory["sensors"]

    sensor_lookup = {
        sensor["sensor_id"]: sensor
        for sensor in all_sensors
    }

    existing_sensors = recent_data["sensors"]

    existing_ids = {
        sensor["sensor_id"]
        for sensor in existing_sensors
    }

    cutoff = datetime.now(timezone.utc) - timedelta(
        days=RECENT_DAYS
    )

    client = OpenAQClient()

    newly_active = []
    failed_again = []
    inactive = []

    print("\n========== RETRY FAILED SENSORS ==========")
    print(f"Sensors to retry: {len(FAILED_SENSOR_IDS)}")

    try:

        for sensor_id in sorted(FAILED_SENSOR_IDS):

            sensor = sensor_lookup.get(sensor_id)

            if not sensor:
                print(f"Sensor {sensor_id}: Not found in inventory")
                continue

            print(
                f"\nChecking {sensor_id} | "
                f"{sensor['city']} - {sensor['pollutant']}"
            )

            try:

                response = client.get(f"sensors/{sensor_id}")

                results = response.get("results", [])

                if not results:
                    print("No metadata found.")
                    inactive.append(sensor_id)
                    continue

                details = results[0]

                last_measurement = (
                    details.get("datetimeLast") or {}
                ).get("utc")

                last_datetime = parse_datetime(last_measurement)

                if last_datetime and last_datetime >= cutoff:

                    sensor_record = sensor.copy()

                    sensor_record["last_measurement_utc"] = (
                        last_measurement
                    )

                    if sensor_id not in existing_ids:

                        newly_active.append(sensor_record)
                        existing_ids.add(sensor_id)

                    print(
                        f"ACTIVE: Last reading "
                        f"{last_measurement}"
                    )

                else:

                    print(
                        f"INACTIVE/OLD: Last reading "
                        f"{last_measurement}"
                    )

                    inactive.append(sensor_id)

            except Exception as error:

                print(f"FAILED: {error}")
                failed_again.append(sensor_id)

    finally:

        client.close()

    # Add newly confirmed active sensors to the existing file.
    existing_sensors.extend(newly_active)

    recent_data["total_recent_sensors"] = len(existing_sensors)
    recent_data["sensors"] = existing_sensors

    with open(RECENT_FILE, "w", encoding="utf-8") as file:
        json.dump(
            recent_data,
            file,
            indent=2,
            ensure_ascii=False
        )

    # Save sensors that still need another check.
    retry_report = {
        "checked_at_utc": datetime.now(timezone.utc).isoformat(),
        "failed_again": failed_again,
        "inactive_or_old": inactive,
        "newly_active_count": len(newly_active),
        "newly_active_sensors": newly_active
    }

    report_file = Path(
        "data/reference/retry_report.json"
    )

    with open(report_file, "w", encoding="utf-8") as file:
        json.dump(
            retry_report,
            file,
            indent=2,
            ensure_ascii=False
        )

    print("\n========== RETRY SUMMARY ==========")
    print(f"Newly active sensors: {len(newly_active)}")
    print(f"Inactive/old sensors: {len(inactive)}")
    print(f"Failed again: {len(failed_again)}")
    print(
        f"Total active sensors now: "
        f"{len(existing_sensors)}"
    )
    print(f"Updated: {RECENT_FILE}")
    print(f"Retry report: {report_file}")

if __name__ == "__main__":
    main()
