import os
import requests
import json
from dotenv import load_dotenv

load_dotenv()

URL = "https://data.cityofnewyork.us/resource/64uk-42ks.json"


def get_building_info(bbl: str):

    token = os.getenv("NYC_APP_TOKEN")
    headers = {"X-App-Token": token} if token else {}

    response = requests.get(
        URL,
        headers=headers,
        params={
            "bbl": bbl,
            "$limit": 10
        },
        timeout=30
    )

    print("Status code:", response.status_code)

    if not response.ok:
        print(response.text)

    response.raise_for_status()

    return response.json()


if __name__ == "__main__":

    print("Fetching building information...")

    records = get_building_info("1018430060")

    print(f"Retrieved {len(records)} property records")

    for record in records:
        print(json.dumps(record, indent=2))