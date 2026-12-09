import os
import requests
import json
from dotenv import load_dotenv

load_dotenv()

URL = "https://data.cityofnewyork.us/resource/wvxf-dwi5.json"


def get_hpd_violations(bin_number: str, limit: int = 100):

    token = os.getenv("NYC_APP_TOKEN")
    headers = {"X-App-Token": token} if token else {}

    response = requests.get(
        URL,
        headers=headers,
        params={
            "bin": bin_number,
            "$limit": limit,
            "$order": "inspectiondate DESC"
        },
        timeout=30
    )

    print("Status code:", response.status_code)

    if not response.ok:
        print(response.text)

    response.raise_for_status()

    return response.json()


if __name__ == "__main__":

    print("Fetching HPD violations...")

    records = get_hpd_violations("1055703")

    print(f"Retrieved {len(records)} HPD violations")

    for record in records[:10]:
        print(json.dumps({
            "violation_id": record.get("violationid"),
            "apartment": record.get("apartment"),
            "class": record.get("class"),
            "inspection_date": record.get("inspectiondate"),
            "description": record.get("novdescription"),
            "status": record.get("violationstatus"),
            "current_status": record.get("currentstatus")
        }, indent=2))
