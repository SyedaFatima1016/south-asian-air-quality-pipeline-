
import json
from pathlib import Path

from src.ingestion.openaq_client import OpenAQClient

SENSOR_ID = 23747


def main():
    client = OpenAQClient()

    try:
        print(f"Checking sensor {SENSOR_ID}...")

        response = client.get(f"sensors/{SENSOR_ID}")

        results = response.get("results", [])

        if not results:
            print("\nNo sensor details returned!")
            print(json.dumps(response, indent=4))
            return

        sensor = results[0]

        print("\n========== SENSOR DETAILS ==========")

        details = {
            "id": sensor.get("id"),
            "name": sensor.get("name"),
            "parameter": sensor.get("parameter"),
            "datetimeFirst": sensor.get("datetimeFirst"),
            "datetimeLast": sensor.get("datetimeLast"),
            "coverage": sensor.get("coverage"),
            "latest": sensor.get("latest")
        }

        print(json.dumps(details, indent=4))

        output_file = (
            Path(__file__).resolve().parents[2]
            / "data"
            / "reference"
            / "sensor_23747_details.json"
        )

        with open(output_file, "w", encoding="utf-8") as file:
            json.dump(response, file, indent=4, ensure_ascii=False)

        print(f"\nSaved sensor details to: {output_file}")

    finally:
        client.close()


if __name__ == "__main__":
    main()
