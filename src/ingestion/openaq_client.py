import os
import requests
from dotenv import load_dotenv

class OpenAQClient:
    """
    A reusable client for interacting with the OpenAQ API v3.
    """

    BASE_URL = "https://api.openaq.org/v3"

    def __init__(self):
        # Load environment variables from .env
        load_dotenv()

        self.api_key = os.getenv("OPENAQ_API_KEY")

        if not self.api_key:
            raise ValueError(
                "OpenAQ API key not found. "
                "Please check your .env file."
            )

        # Create a reusable HTTP session
        self.session = requests.Session()

        self.session.headers.update({
            "X-API-Key": self.api_key,
            "Accept": "application/json"
        })

    def get(self, endpoint, params=None):
        """
        Send a GET request to OpenAQ and return JSON data.
        """

        url = f"{self.BASE_URL}/{endpoint.lstrip('/')}"

        try:
            response = self.session.get(
                url,
                params=params,
                timeout=30
            )

            response.raise_for_status()

            return response.json()

        except requests.exceptions.HTTPError as error:
            print(f"HTTP error: {error}")
            raise

        except requests.exceptions.ConnectionError as error:
            print(f"Connection error: {error}")
            raise

        except requests.exceptions.Timeout as error:
            print(f"Request timed out: {error}")
            raise

    def get_locations_near_city(
        self,
        latitude,
        longitude,
        radius=25000,
        limit=100
    ):
        """
        Retrieve monitoring locations within a radius
        of a given city's coordinates.

        Radius is measured in meters.
        """

        params = {
            "coordinates": f"{latitude},{longitude}",
            "radius": radius,
            "limit": limit,
            "page": 1
        }

        data = self.get("locations", params=params)

        return data


    def close(self):
        """
        Close the HTTP session.
        """

        self.session.close()
