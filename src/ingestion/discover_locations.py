
import json
from datetime import datetime, timezone
from pathlib import Path
from src.ingestion.openaq_client import OpenAQClient
from config.cities import CITIES

# Project root directory
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Where discovery metadata will be saved
OUTPUT_DIR = PROJECT_ROOT / "data" / "reference"

def get_sensor_information(location):
    """
    Extract sensor information from a location.
    """

    sensors = []

    for sensor in location.get("sensors", []):

        parameter = sensor.get("parameter", {})

        sensors.append({
            "sensor_id": sensor.get("id"),
            "sensor_name": sensor.get("name"),
            "parameter_id": parameter.get("id"),
            "parameter_name": parameter.get("name"),
            "unit": parameter.get("units")
        })

    return sensors


def discover_city_locations(client, city_name, city_info):
    """
    Discover monitoring locations for one city.
    """

    print(f"\nDiscovering stations in {city_name}...")

    locations = client.get_locations_near_city(
        latitude=city_info["latitude"],
        longitude=city_info["longitude"],
        radius=25000,
        limit=100
    )

    city_results = []

    for location in locations:

        coordinates = location.get("coordinates", {})

        station = {
            "city": city_name,
            "country": city_info["country"],
            "country_code": city_info["country_code"],
            "city_timezone": city_info["timezone"],

            "location_id": location.get("id"),
            "location_name": location.get("name"),

            "latitude": coordinates.get("latitude"),
            "longitude": coordinates.get("longitude"),

            "is_mobile": location.get("isMobile"),
            "is_monitor": location.get("isMonitor"),

            "location_timezone": location.get("timezone"),

            "sensors": get_sensor_information(location)
        }

        city_results.append(station)

    print(
        f"Found {len(city_results)} locations "
        f"for {city_name}"
    )

    return city_results


def main():

    client = OpenAQClient()

    all_results = []

    try:

        for city_name, city_info in CITIES.items():

            city_locations = discover_city_locations(
                client,
                city_name,
                city_info
            )

            all_results.extend(city_locations)

    finally:
        client.close()

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    output_file = (
        OUTPUT_DIR / "monitoring_locations.json"
    )

    output_data = {
        "ingested_at": datetime.now(
            timezone.utc
        ).isoformat(),

        "source": "OpenAQ API v3",

        "search_radius_meters": 25000,

        "cities": list(CITIES.keys()),

        "total_locations": len(all_results),

        "locations": all_results
    }

    with open(output_file, "w", encoding="utf-8") as file:

        json.dump(
            output_data,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\n--------------------------------")
    print("DISCOVERY COMPLETED")
    print("--------------------------------")

    print(f"Total locations: {len(all_results)}")

    print(f"Saved to: {output_file}")


if __name__ == "__main__":
    main()
