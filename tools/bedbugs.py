import os
import requests
import json
from dotenv import load_dotenv

load_dotenv()

URL = "https://data.cityofnewyork.us/resource/wz6d-d3jb.json"


def get_bedbug_history(bin_number: str, limit: int = 100):

    token = os.getenv("NYC_APP_TOKEN")
    headers = {"X-App-Token": token} if token else {}

    response = requests.get(
        URL,
        headers=headers,
        params={
            "bin": bin_number,
            "$limit": limit
        },
        timeout=30
    )

    print("Status code:", response.status_code)

    if not response.ok:
        print(response.text)

    response.raise_for_status()

    return response.json()


if __name__ == "__main__":

    print("Fetching bedbug history...")

    records = get_bedbug_history("1055703")

    print(f"Retrieved {len(records)} bedbug reports")

    for record in records:
        print(json.dumps(record, indent=2))