import json
from pathlib import Path
from collections import Counter

PROJECT_ROOT = Path(__file__).resolve().parents[2]

INPUT_FILE = (
    PROJECT_ROOT
    / "data"
    / "reference"
    / "monitoring_locations.json"
)

OUTPUT_FILE = (
    PROJECT_ROOT
    / "data"
    / "reference"
    / "target_sensors.json"
)

TARGET_POLLUTANTS = {
    "pm25": "PM2.5",
    "pm2.5": "PM2.5",
    "pm10": "PM10",
    "no2": "NO2",
    "o3": "O3"
}

def normalize_pollutant(parameter_name):
    if not parameter_name:
        return None

    normalized = parameter_name.lower().strip()
    return TARGET_POLLUTANTS.get(normalized)

def main():
    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Location file not found: {INPUT_FILE}"
        )

    with open(INPUT_FILE, "r", encoding="utf-8") as file:
        discovery_data = json.load(file)

    locations = discovery_data.get("locations", [])

    target_sensors = []
    seen_sensor_ids = set()

    for location in locations:
        for sensor in location.get("sensors", []):
            sensor_id = sensor.get("sensor_id")

            pollutant = normalize_pollutant(
                sensor.get("parameter_name")
            )

            if not sensor_id or not pollutant:
                continue

            if sensor_id in seen_sensor_ids:
                continue

            seen_sensor_ids.add(sensor_id)

            target_sensors.append({
                "sensor_id": sensor_id,
                "sensor_name": sensor.get("sensor_name"),
                "pollutant": pollutant,
                "unit": sensor.get("unit"),
                "location_id": location.get("location_id"),
                "location_name": location.get("location_name"),
                "city": location.get("city"),
                "country": location.get("country"),
                "latitude": location.get("latitude"),
                "longitude": location.get("longitude"),
                "timezone": location.get("location_timezone")
                    or location.get("city_timezone")
            })

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    output_data = {
        "source": "OpenAQ API v3",
        "total_sensors": len(target_sensors),
        "pollutant_counts": dict(
            Counter(sensor["pollutant"] for sensor in target_sensors)
        ),
        "sensors": target_sensors
    }

    with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
        json.dump(
            output_data,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\n========== SENSOR INVENTORY ==========")
    print(f"Total target sensors: {len(target_sensors)}")

    pollutant_counts = Counter(
        sensor["pollutant"] for sensor in target_sensors
    )

    for pollutant in ["PM2.5", "PM10", "NO2", "O3"]:
        print(
            f"{pollutant}: "
            f"{pollutant_counts.get(pollutant, 0)} sensors"
        )

    print("\nSensors by city:")

    city_counts = Counter(
        sensor["city"] for sensor in target_sensors
    )

    for city, count in city_counts.items():
        print(f"{city}: {count}")

    print(f"\nSaved inventory to: {OUTPUT_FILE}")

if __name__ == "__main__":
    main()
