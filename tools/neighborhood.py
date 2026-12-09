import os
import requests
import json

from datetime import datetime, timedelta
from dotenv import load_dotenv

load_dotenv()

URL = "https://data.cityofnewyork.us/resource/erm2-nwe9.json"


def get_neighborhood_complaints(
    latitude: float,
    longitude: float,
    radius: int = 250,
    days: int = 365,
    limit: int = 1000
):

    token = os.getenv("NYC_APP_TOKEN")
    headers = {"X-App-Token": token} if token else {}

    start_date = (
        datetime.now() - timedelta(days=days)
    ).strftime("%Y-%m-%dT00:00:00")

    where = (
        f"within_circle(location, {latitude}, "
        f"{longitude}, {radius}) "
        f"AND created_date >= '{start_date}'"
    )

    response = requests.get(
        URL,
        headers=headers,
        params={
            "$where": where,
            "$limit": limit,
            "$order": "created_date DESC, unique_key DESC"
        },
        timeout=30
    )

    print("Status code:", response.status_code)

    if not response.ok:
        print(response.text)

    response.raise_for_status()

    return response.json()


if __name__ == "__main__":

    print("Fetching neighborhood complaints...")

    records = get_neighborhood_complaints(
        latitude=40.800169,
        longitude=-73.961529
    )

    print(f"Retrieved {len(records)} neighborhood complaints")

    for record in records[:10]:
        print(json.dumps({
            "unique_key": record.get("unique_key"),
            "created_date": record.get("created_date"),
            "complaint_type": record.get("complaint_type"),
            "descriptor": record.get("descriptor"),
            "incident_address": record.get("incident_address"),
            "status": record.get("status"),
            "latitude": record.get("latitude"),
            "longitude": record.get("longitude")
        }, indent=2))

    from collections import Counter

    categories = Counter(
        record.get("complaint_type", "Unknown")
        for record in records
    )

    print("\nMost common neighborhood complaints:")

    for category, count in categories.most_common(15):
        print(f"{category}: {count}")