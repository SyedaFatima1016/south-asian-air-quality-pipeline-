
import json
from pathlib import Path
from src.ingestion.openaq_client import OpenAQClient

PROJECT_ROOT = Path(__file__).resolve().parents[2]

SENSOR_FILE = (
    PROJECT_ROOT
    / "data"
    / "reference"
    / "target_sensors.json"
)


def main():
    with open(SENSOR_FILE, "r", encoding="utf-8") as file:
        data = json.load(file)

    sensors = [
        sensor
        for sensor in data.get("sensors", [])
        if sensor.get("city") == "Karachi"
        and sensor.get("pollutant") == "PM2.5"
    ]

    # Inspect only the first 20 sensors for now.
    candidates = sensors[:20]

    client = OpenAQClient()
    results = []

    try:
        print("\nChecking Karachi PM2.5 sensors...\n")

        for candidate in candidates:
            sensor_id = candidate["sensor_id"]

            try:
                response = client.get(f"sensors/{sensor_id}")
                sensor_results = response.get("results", [])

                if not sensor_results:
                    print(f"Sensor {sensor_id}: No metadata")
                    continue

                sensor = sensor_results[0]

                last_datetime = (
                    sensor.get("datetimeLast") or {}
                ).get("utc")

                results.append({
                    "sensor_id": sensor_id,
                    "city": candidate["city"],
                    "pollutant": candidate["pollutant"],
                    "last_measurement": last_datetime
                })

                print(
                    f"Sensor: {sensor_id} | "
                    f"Last measurement: {last_datetime}"
                )

            except Exception as error:
                print(f"Sensor {sensor_id}: Error - {error}")

    finally:
        client.close()

    results.sort(
        key=lambda item: item["last_measurement"] or "",
        reverse=True
    )

    print("\n========== TOP CANDIDATES ==========")

    for result in results[:10]:
        print(
            f"Sensor: {result['sensor_id']} | "
            f"Last measurement: {result['last_measurement']}"
        )

    output_file = (
        PROJECT_ROOT
        / "data"
        / "reference"
        / "karachi_pm25_sensor_check.json"
    )

    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(results, file, indent=4)

    print(f"\nResults saved to: {output_file}")


if __name__ == "__main__":
    main()
