import os
import requests
import json
from dotenv import load_dotenv

load_dotenv()

URL = "https://data.cityofnewyork.us/resource/erm2-nwe9.json"


def get_311_requests(address: str, borough: str, limit: int = 100):

    token = os.getenv("NYC_APP_TOKEN")

    headers = {}

    if token:
        headers["X-App-Token"] = token

    response = requests.get(
        URL,
        headers=headers,
        params={
            "incident_address": address.upper(),
            "borough": borough.upper(),
            "$limit": limit,
            "$order": "created_date DESC"
        },
        timeout=30
    )

    response.raise_for_status()

    return response.json()


if __name__ == "__main__":

    records = get_311_requests(
        "72 WEST 108 STREET",
        "MANHATTAN"
    )

    print(f"Retrieved {len(records)} records")

    for record in records[:10]:
        print(json.dumps({
            "id": record.get("unique_key"),
            "date": record.get("created_date"),
            "complaint": record.get("complaint_type"),
            "description": record.get("descriptor"),
            "status": record.get("status"),
            "agency": record.get("agency"),
            "resolution": record.get("resolution_description")
        }, indent=2))