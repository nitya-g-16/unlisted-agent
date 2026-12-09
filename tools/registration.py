import os
import requests
import json
from dotenv import load_dotenv

load_dotenv()

REGISTRATION_URL = "https://data.cityofnewyork.us/resource/tesw-yqqr.json"

CONTACTS_URL = "https://data.cityofnewyork.us/resource/feu5-w2e2.json"


def fetch_records(url, params):

    token = os.getenv("NYC_APP_TOKEN")
    headers = {"X-App-Token": token} if token else {}

    response = requests.get(
        url,
        headers=headers,
        params=params,
        timeout=30
    )

    print("Status code:", response.status_code)

    if not response.ok:
        print(response.text)

    response.raise_for_status()

    return response.json()


def get_registration(bin_number: str):

    return fetch_records(
        REGISTRATION_URL,
        {
            "bin": bin_number,
            "$order": "lastregistrationdate DESC",
            "$limit": 100
        }
    )


def get_registration_contacts(registration_id: str):

    return fetch_records(
        CONTACTS_URL,
        {
            "registrationid": registration_id,
            "$limit": 100
        }
    )


if __name__ == "__main__":

    print("Fetching property registration...")

    registrations = get_registration("1055703")

    print(f"Retrieved {len(registrations)} registrations")

    for record in registrations:
        print(json.dumps(record, indent=2))

    if registrations:

        registration_id = registrations[0]["registrationid"]

        print("\nFetching registration contacts...")

        contacts = get_registration_contacts(registration_id)

        print(f"Retrieved {len(contacts)} contacts")

        for contact in contacts:
            print(json.dumps(contact, indent=2))
            