import os
import requests
import json
from dotenv import load_dotenv

load_dotenv()

URL = "https://data.cityofnewyork.us/resource/59kj-x8nc.json"


def get_housing_litigation(building_id: str, limit: int = 100):

    token = os.getenv("NYC_APP_TOKEN")
    headers = {"X-App-Token": token} if token else {}

    response = requests.get(
        URL,
        headers=headers,
        params={
            "buildingid": building_id,
            "$limit": limit,
            "$order": "caseopendate DESC, litigationid DESC"
        },
        timeout=30
    )

    print("Status code:", response.status_code)

    if not response.ok:
        print(response.text)

    response.raise_for_status()

    return response.json()


if __name__ == "__main__":

    print("Fetching housing litigation history...")

    records = get_housing_litigation("37765")

    print(f"Retrieved {len(records)} litigation records")

    for record in records[:10]:
        print(json.dumps(record, indent=2))