import os
import requests
import json
from dotenv import load_dotenv

load_dotenv()

URL = "https://data.cityofnewyork.us/resource/ygpa-z7cr.json"


def get_hpd_complaints(building_id: str, limit: int = 100):

    token = os.getenv("NYC_APP_TOKEN")
    headers = {"X-App-Token": token} if token else {}

    response = requests.get(
        URL,
        headers=headers,
        params={
            "building_id": building_id,
            "$limit": limit,
            "$order": "received_date DESC, problem_id DESC"
        },
        timeout=30
    )

    print("Status code:", response.status_code)

    if not response.ok:
        print(response.text)

    response.raise_for_status()

    return response.json()


if __name__ == "__main__":

    print("Fetching HPD complaints...")

    records = get_hpd_complaints("37765")

    print(f"Retrieved {len(records)} HPD complaint problems")

    for record in records[:10]:
        print(json.dumps(record, indent=2))