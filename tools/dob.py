import os
import requests
import json
from dotenv import load_dotenv

load_dotenv()

URL = "https://data.cityofnewyork.us/resource/3h2n-5cm9.json"


def get_dob_violations(bin_number: str, limit: int = 100):

    token = os.getenv("NYC_APP_TOKEN")
    headers = {"X-App-Token": token} if token else {}

    response = requests.get(
        URL,
        headers=headers,
        params={
            "bin": bin_number,
            "$limit": limit,
            "$order": "issue_date DESC"
        },
        timeout=30
    )

    print("Status code:", response.status_code)

    if not response.ok:
        print(response.text)

    response.raise_for_status()

    return response.json()


if __name__ == "__main__":

    print("Fetching DOB violations...")

    records = get_dob_violations("1055703")

    print(f"Retrieved {len(records)} DOB violations")

    for record in records[:10]:
        print(json.dumps(record, indent=2))