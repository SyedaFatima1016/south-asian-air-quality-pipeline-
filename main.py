from src.ingestion.openaq_client import OpenAQClient

def main():

    client = OpenAQClient()

    try:
        print("Connecting to OpenAQ API...")

        data = client.get_locations_near_city(
            latitude=24.8607,
            longitude=67.0011,
            radius=25000
        )

        locations = data.get("results", [])

        print("\nConnection successful!")
        print(f"Locations found: {len(locations)}")

        print("\nMonitoring locations in Karachi:\n")

        for location in locations[:10]:

            print(
                f"ID: {location.get('id')} | "
                f"Name: {location.get('name')} | "
                f"Country: {location.get('country', {}).get('name')} | "
                f"Timezone: {location.get('timezone')}"
            )

    finally:
        client.close()

if __name__ == "__main__":
    main()
