
import json
import time
from pathlib import Path
from datetime import datetime, timezone, timedelta
from src.ingestion.openaq_client import OpenAQClient

INVENTORY_FILE = Path("data/reference/target_sensors.json")
OUTPUT_FILE = Path("data/reference/recent_sensors.json")

# Test a maximum of five candidate sensors per city/pollutant.
MAX_CANDIDATES = 20

# Consider a sensor recent if its last measurement
# was recorded within the previous seven days.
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

    sensors = inventory["sensors"]

    # Group sensors by city and pollutant.
    grouped_sensors = {}

    for sensor in sensors:
        key = (sensor["city"], sensor["pollutant"])

        grouped_sensors.setdefault(key, []).append(sensor)

    client = OpenAQClient()

    recent_sensors = []
    checked_count = 0
    cutoff = datetime.now(timezone.utc) - timedelta(days=RECENT_DAYS)

    print("\n========== RECENT SENSOR DISCOVERY ==========")

    try:
        for (city, pollutant), city_sensors in sorted(grouped_sensors.items()):

            PRIORITY_SENSOR_IDS = {13368464}

            candidates = city_sensors[:MAX_CANDIDATES]

            priority_sensors = [
                sensor for sensor in city_sensors
                if sensor["sensor_id"] in PRIORITY_SENSOR_IDS
            ]

            for sensor in priority_sensors:
                if sensor not in candidates:
                    candidates.append(sensor)

            print(f"\n{city} - {pollutant}")
            print(f"Checking {len(candidates)} candidate sensors...")

            for sensor in candidates:
                sensor_id = sensor["sensor_id"]
                checked_count += 1

                try:
                    response = client.get(f"sensors/{sensor_id}")

                    results = response.get("results", [])

                    if not results:
                        print(f"Sensor {sensor_id}: No metadata found")
                        continue

                    details = results[0]

                    last_measurement = (
                        details.get("datetimeLast") or {}
                    ).get("utc")

                    last_datetime = parse_datetime(last_measurement)

                    if last_datetime and last_datetime >= cutoff:
                        sensor_record = sensor.copy()
                        sensor_record["last_measurement_utc"] = last_measurement

                        recent_sensors.append(sensor_record)

                        print(
                            f"ACTIVE: {sensor_id} | "
                            f"Last reading: {last_measurement}"
                        )
                    else:
                        print(
                            f"INACTIVE/OLD: {sensor_id} | "
                            f"Last reading: {last_measurement}"
                        )

                except Exception as error:
                    print(f"ERROR for sensor {sensor_id}: {error}")

                # Small pause between API requests.
                time.sleep(0.2)

    finally:
        client.close()

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    output = {
        "source": "OpenAQ API v3",
        "checked_sensors": checked_count,
        "recent_days_threshold": RECENT_DAYS,
        "total_recent_sensors": len(recent_sensors),
        "sensors": recent_sensors
    }

    with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
        json.dump(output, file, indent=2, ensure_ascii=False)

    print("\n========== DISCOVERY SUMMARY ==========")
    print(f"Total sensors checked: {checked_count}")
    print(f"Recently active sensors: {len(recent_sensors)}")
    print(f"Saved results to: {OUTPUT_FILE}")

    print("\nActive sensors by city and pollutant:")

    for key in sorted(grouped_sensors):
        city, pollutant = key

        count = sum(
            1 for sensor in recent_sensors
            if sensor["city"] == city
            and sensor["pollutant"] == pollutant
        )

        print(f"{city} - {pollutant}: {count}")


if __name__ == "__main__":
    main()
