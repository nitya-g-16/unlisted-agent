import os
import math
import requests
from dotenv import load_dotenv

load_dotenv()

BASE_URL = "https://maps.googleapis.com/maps/api/streetview"


def calculate_heading(lat1, lon1, lat2, lon2):
    lat1 = math.radians(lat1)
    lat2 = math.radians(lat2)
    delta_lon = math.radians(lon2 - lon1)

    x = math.sin(delta_lon) * math.cos(lat2)
    y = (
        math.cos(lat1) * math.sin(lat2)
        - math.sin(lat1) * math.cos(lat2)
        * math.cos(delta_lon)
    )

    return (math.degrees(math.atan2(x, y)) + 360) % 360


def get_streetview_image(latitude, longitude):
    api_key = os.getenv("GOOGLE_MAPS_API_KEY")

    if not api_key:
        return None

    try:
        metadata = requests.get(
            f"{BASE_URL}/metadata",
            params={
                "location": f"{latitude},{longitude}",
                "radius": 50,
                "source": "outdoor",
                "key": api_key
            },
            timeout=8
        )

        metadata.raise_for_status()
        data = metadata.json()

        if data.get("status") != "OK":
            return None

        panorama = data["location"]

        heading = calculate_heading(
            panorama["lat"],
            panorama["lng"],
            latitude,
            longitude
        )

        image = requests.get(
            BASE_URL,
            params={
                "pano": data["pano_id"],
                "size": "640x400",
                "heading": round(heading, 2),
                "pitch": 12,
                "fov": 85,
                "return_error_code": "true",
                "key": api_key
            },
            timeout=8
        )

        if (
            image.ok
            and image.headers.get(
                "Content-Type", ""
            ).startswith("image/")
        ):
            return image.content

        return None

    except (requests.RequestException, ValueError, KeyError):
        return None