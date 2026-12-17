
import json
from pathlib import Path
from pprint import pprint

PROJECT_ROOT = Path(__file__).resolve().parents[2]

SENSOR_FILE = (
    PROJECT_ROOT
    / "data"
    / "reference"
    / "target_sensors.json"
)

with open(SENSOR_FILE, "r", encoding="utf-8") as file:
    data = json.load(file)

sensors = data.get("sensors", [])

target_sensor_id = 13368464

for sensor in sensors:
    if sensor.get("sensor_id") == target_sensor_id:
        print("\n========== SENSOR METADATA ==========")
        pprint(sensor)
        break
else:
    print(f"Sensor {target_sensor_id} not found.")
