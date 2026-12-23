import json
from pathlib import Path
from datetime import datetime, timezone, timedelta
from src.ingestion.openaq_client import OpenAQClient

# ==============================
# CONFIGURATION
# ==============================

SENSORS_FILE = Path("data/reference/recent_sensors.json")

DAYS_BACK = 30
API_LIMIT = 1000

# Start with a controlled test.
TEST_MODE = False 
TEST_SENSOR_ID = 13368464

# ==============================
# HELPER FUNCTIONS
# ==============================

def get_date_range():

    end_date = datetime.now(timezone.utc)

    start_date = end_date - timedelta(days=DAYS_BACK)

    datetime_from = start_date.isoformat(
        timespec="seconds"
    ).replace("+00:00", "Z")

    datetime_to = end_date.isoformat(
        timespec="seconds"
    ).replace("+00:00", "Z")

    return datetime_from, datetime_to


def save_raw_response(response, sensor, page, start_date, end_date):

    city = sensor["city"].lower()
    pollutant = sensor["pollutant"].lower().replace(".", "")

    output_directory = (
        Path("data/raw/hours")
        / city
        / pollutant
        / f"{start_date}_{end_date}"
    )

    output_directory.mkdir(
        parents=True,
        exist_ok=True
    )

    output_file = (
        output_directory
        / f"sensor_{sensor['sensor_id']}_page_{page}.json"
    )

    with open(output_file, "w", encoding="utf-8") as file:

        json.dump(
            response,
            file,
            indent=2,
            ensure_ascii=False
        )

    return output_file

# ==============================
# FETCH SENSOR MEASUREMENTS
# ==============================

def fetch_sensor_data(client, sensor, datetime_from, datetime_to):

    sensor_id = sensor["sensor_id"]

    page = 1
    total_records = 0

    start_date = datetime_from[:10]
    end_date = datetime_to[:10]

    print(
        f"\nFetching sensor {sensor_id} | "
        f"{sensor['city']} - {sensor['pollutant']}"
    )

    while True:

        params = {
            "datetime_from": datetime_from,
            "datetime_to": datetime_to,
            "limit": API_LIMIT,
            "page": page
        }

        response = client.get(
            f"sensors/{sensor_id}/hours",
            params=params
        )

        measurements = response.get("results", [])

        output_file = save_raw_response(
            response,
            sensor,
            page,
            start_date,
            end_date
        )

        record_count = len(measurements)

        total_records += record_count

        print(
            f"Page {page}: {record_count} records saved "
            f"to {output_file}"
        )

        if record_count < API_LIMIT:
            break

        page += 1

    print(
        f"Sensor {sensor_id} completed. "
        f"Total records: {total_records}"
    )

    return total_records


# ==============================
# MAIN
# ==============================

def main():

    with open(SENSORS_FILE, "r", encoding="utf-8") as file:

        data = json.load(file)

    sensors = data["sensors"]

    if TEST_MODE:

        sensors = [
            sensor for sensor in sensors
            if sensor["sensor_id"] == TEST_SENSOR_ID
        ]

        if not sensors:
            raise ValueError(
                f"Test sensor {TEST_SENSOR_ID} "
                "was not found in recent_sensors.json"
            )

    datetime_from, datetime_to = get_date_range()

    print("\n========== MULTI-SENSOR DATA INGESTION ==========")

    print(f"Date from: {datetime_from}")
    print(f"Date to: {datetime_to}")
    print(f"Days covered: {DAYS_BACK}")
    print(f"Sensors selected: {len(sensors)}")
    print(f"Test mode: {TEST_MODE}")

    client = OpenAQClient()

    successful_sensors = 0
    failed_sensors = []
    total_records = 0

    try:

        for sensor in sensors:

            try:

                records = fetch_sensor_data(
                    client,
                    sensor,
                    datetime_from,
                    datetime_to
                )

                total_records += records
                successful_sensors += 1

            except Exception as error:

                sensor_id = sensor["sensor_id"]

                print(
                    f"ERROR: Sensor {sensor_id} failed: {error}"
                )

                failed_sensors.append({
                    "sensor_id": sensor_id,
                    "city": sensor["city"],
                    "pollutant": sensor["pollutant"],
                    "error": str(error)
                })

    finally:

        client.close()

    print("\n========== INGESTION SUMMARY ==========")

    print(f"Sensors selected: {len(sensors)}")
    print(f"Successful sensors: {successful_sensors}")
    print(f"Failed sensors: {len(failed_sensors)}")
    print(f"Total hourly records: {total_records}")

    if failed_sensors:

        print("\nFailed sensor details:")

        for sensor in failed_sensors:
            print(sensor)

    print("\n========== INGESTION COMPLETED ==========")


if __name__ == "__main__":
    main()
