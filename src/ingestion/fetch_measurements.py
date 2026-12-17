
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

from src.ingestion.openaq_client import OpenAQClient


PROJECT_ROOT = Path(__file__).resolve().parents[2]

SENSOR_FILE = (
    PROJECT_ROOT / "data" / "reference" / "target_sensors.json"
)

RAW_DIR = PROJECT_ROOT / "data" / "raw" / "hours"

PAGE_LIMIT = 1000
DAYS_TO_FETCH = 7
TEST_SENSOR_ID = 13368464


def load_sensors():
    with open(SENSOR_FILE, "r", encoding="utf-8") as file:
        data = json.load(file)

    return data.get("sensors", [])


def fetch_sensor_hours(client, sensor):
    sensor_id = sensor["sensor_id"]

    end_time = datetime.now(timezone.utc)
    start_time = end_time - timedelta(days=DAYS_TO_FETCH)

    params = {
        "datetime_from": start_time.isoformat(),
        "datetime_to": end_time.isoformat(),
        "limit": PAGE_LIMIT,
        "page": 1
    }

    page = 1
    total_records = 0

    while True:
        params["page"] = page

        print(
            f"Fetching sensor {sensor_id} "
            f"({sensor['city']} - {sensor['pollutant']}), "
            f"page {page}..."
        )

        response_data = client.get(
            f"sensors/{sensor_id}/hours",
            params=params
        )

        results = response_data.get("results", [])

        city = sensor["city"].lower()
        pollutant = sensor["pollutant"].lower().replace(".", "")

        output_dir = RAW_DIR / city / pollutant
        output_dir.mkdir(parents=True, exist_ok=True)

        output_file = (
            output_dir / f"sensor_{sensor_id}_page_{page}.json"
        )

        with open(output_file, "w", encoding="utf-8") as file:
            json.dump(
                response_data,
                file,
                indent=4,
                ensure_ascii=False
            )

        total_records += len(results)

        print(f"Saved {len(results)} records to {output_file}")

        if len(results) < PAGE_LIMIT:
            break

        page += 1

    print(
        f"Sensor {sensor_id} completed. "
        f"Total records: {total_records}"
    )

    return total_records


def main():
    sensors = load_sensors()

    test_sensor = next(
        (
            sensor for sensor in sensors
            if sensor["sensor_id"] == TEST_SENSOR_ID
        ),
        None
    )

    if test_sensor is None:
        raise ValueError(
            f"Sensor {TEST_SENSOR_ID} not found in inventory."
        )

    client = OpenAQClient()

    try:
        print("\n========== HOURLY DATA TEST ==========")

        total_records = fetch_sensor_hours(client, test_sensor)

        print("\n========== TEST COMPLETED ==========")
        print(f"City: {test_sensor['city']}")
        print(f"Pollutant: {test_sensor['pollutant']}")
        print(f"Sensor ID: {test_sensor['sensor_id']}")
        print(f"Records collected: {total_records}")

    finally:
        client.close()


if __name__ == "__main__":
    main()
