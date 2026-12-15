
import os
import requests
from dotenv import load_dotenv


class OpenAQClient:

    BASE_URL = "https://api.openaq.org/v3"

    def __init__(self):

        load_dotenv()

        self.api_key = os.getenv("OPENAQ_API_KEY")

        if not self.api_key:
            raise ValueError("OpenAQ API key not found.")

        self.session = requests.Session()

        self.session.headers.update({
            "X-API-Key": self.api_key,
            "Accept": "application/json"
        })

    def get(self, endpoint, params=None):

        url = f"{self.BASE_URL}/{endpoint.lstrip('/')}"

        response = self.session.get(
            url,
            params=params,
            timeout=30
        )

        response.raise_for_status()

        return response.json()

    def get_locations_near_city(
        self,
        latitude,
        longitude,
        radius=25000,
        limit=100
    ):

        all_locations = []
        page = 1

        while True:

            params = {
                "coordinates": f"{latitude},{longitude}",
                "radius": radius,
                "limit": limit,
                "page": page
            }

            data = self.get("locations", params=params)

            locations = data.get("results", [])

            if not locations:
                break

            all_locations.extend(locations)

            print(
                f"Retrieved page {page}: "
                f"{len(locations)} locations"
            )

            if len(locations) < limit:
                break

            page += 1

        return all_locations

    # IMPORTANT: This method must be INSIDE the class
    def close(self):
        self.session.close()
