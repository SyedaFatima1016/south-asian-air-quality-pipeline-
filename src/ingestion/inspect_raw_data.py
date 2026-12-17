
import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

INPUT_FILE = (
    PROJECT_ROOT
    / "data"
    / "raw"
    / "hours"
    / "karachi"
    / "pm25"
    / "sensor_13368464_page_1.json"
)


def main():
    with open(INPUT_FILE, "r", encoding="utf-8") as file:
        data = json.load(file)

    records = data.get("results", [])

    print("\n========== RAW DATA INSPECTION ==========")

    print(f"Total records: {len(records)}")
    print(f"Response metadata: {data.get('meta')}")

    if not records:
        print("No measurement records found.")
        return

    print("\nAvailable fields:")
    print(list(records[0].keys()))

    print("\nFirst 3 measurement records:")

    for record in records[:3]:
        print(json.dumps(record, indent=4))

    print("\n========== TIMESTAMP SUMMARY ==========")

    for record in records:
        print(record.get("period"))

    print("\n========== INSPECTION COMPLETED ==========")


if __name__ == "__main__":
    main()
