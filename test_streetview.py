import os
import requests
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("GOOGLE_MAPS_API_KEY")

if not api_key:
    raise ValueError("Google Maps API key is missing from .env")

params = {
    "location": "72 W 108th St, Manhattan, NY",
    "key": api_key
}

response = requests.get(
    "https://maps.googleapis.com/maps/api/streetview/metadata",
    params=params,
    timeout=20
)

print("HTTP status:", response.status_code)
print(response.json())

if response.json().get("status") == "OK":
    params.update({
        "size": "640x400",
        "fov": 90,
        "pitch": 10,
        "return_error_code": "true"
    })

    image = requests.get(
        "https://maps.googleapis.com/maps/api/streetview",
        params=params,
        timeout=20
    )

    if image.ok and image.headers.get("Content-Type", "").startswith("image/"):
        with open("test_building.jpg", "wb") as f:
            f.write(image.content)

        print("Street View image retrieved successfully!")
    else:
        print("Image request failed:", image.status_code)