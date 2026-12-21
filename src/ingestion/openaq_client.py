import os
import time
import requests

from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from dotenv import load_dotenv

class OpenAQClient:

    BASE_URL = "https://api.openaq.org/v3"

    # Stay below both the per-minute and hourly limits.
    MIN_REQUEST_INTERVAL = 2.1

    MAX_RETRIES = 3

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

        self.last_request_time = 0

    def _wait_before_request(self):

        elapsed = time.monotonic() - self.last_request_time

        remaining = self.MIN_REQUEST_INTERVAL - elapsed

        if remaining > 0:
            time.sleep(remaining)

    def _get_reset_wait(self, response):

        # Prefer Retry-After when provided.
        retry_after = response.headers.get("Retry-After")

        if retry_after:

            try:
                return max(1, float(retry_after))

            except ValueError:
                try:
                    retry_date = parsedate_to_datetime(retry_after)

                    if retry_date.tzinfo is None:
                        retry_date = retry_date.replace(
                            tzinfo=timezone.utc
                        )

                    seconds = (
                        retry_date - datetime.now(timezone.utc)
                    ).total_seconds()

                    return max(1, seconds)

                except (TypeError, ValueError):
                    pass

        # Otherwise, use OpenAQ's rate-limit reset header.
        reset_value = response.headers.get("x-ratelimit-reset")

        if reset_value:

            try:
                reset_number = float(reset_value)

                # Large values are treated as Unix timestamps.
                if reset_number > 1_000_000_000:
                    wait_seconds = (
                        reset_number - time.time()
                    )

                else:
                    wait_seconds = reset_number

                return max(1, wait_seconds)

            except ValueError:
                pass

        # Safe fallback if no usable reset information is available.
        return 60

    def get(self, endpoint, params=None):

        url = f"{self.BASE_URL}/{endpoint.lstrip('/')}"

        for attempt in range(self.MAX_RETRIES + 1):

            self._wait_before_request()

            try:

                response = self.session.get(
                    url,
                    params=params,
                    timeout=30
                )

                self.last_request_time = time.monotonic()

                # Handle rate limiting.
                if response.status_code == 429:

                    if attempt == self.MAX_RETRIES:
                        response.raise_for_status()

                    wait_seconds = self._get_reset_wait(response)

                    print(
                        f"Rate limit reached. "
                        f"Waiting {wait_seconds:.1f} seconds..."
                    )

                    time.sleep(wait_seconds + 1)

                    continue

                # Retry temporary server errors.
                if response.status_code in (500, 502, 503, 504):

                    if attempt == self.MAX_RETRIES:
                        response.raise_for_status()

                    wait_seconds = 2 ** attempt

                    print(
                        f"OpenAQ server error "
                        f"({response.status_code}). "
                        f"Retrying in {wait_seconds} seconds..."
                    )

                    time.sleep(wait_seconds)

                    continue

                response.raise_for_status()

                return response.json()

            except (requests.Timeout, requests.ConnectionError) as error:

                if attempt == self.MAX_RETRIES:
                    raise

                wait_seconds = 2 ** attempt

                print(
                    f"Connection problem: {error}. "
                    f"Retrying in {wait_seconds} seconds..."
                )

                time.sleep(wait_seconds)

        raise RuntimeError("OpenAQ request failed after all retries.")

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

    def close(self):

        self.session.close()
