import os
import requests
from dotenv import load_dotenv

load_dotenv()

token = os.getenv("NYC_APP_TOKEN")

print("Token loaded:", bool(token))

base = "https://data.cityofnewyork.us"

tests = [
    (
        "API v2 without token",
        f"{base}/resource/erm2-nwe9.json",
        {},
        {"$limit": 5}
    ),
    (
        "API v2 with token",
        f"{base}/resource/erm2-nwe9.json",
        {"X-App-Token": token},
        {"$limit": 5}
    ),
    (
        "API v3 with token",
        f"{base}/api/v3/views/erm2-nwe9/query.json",
        {"X-App-Token": token},
        {"pageNumber": 1, "pageSize": 5}
    )
]

for name, url, headers, params in tests:
    print(f"\n--- {name} ---")

    try:
        response = requests.get(
            url,
            headers=headers,
            params=params,
            timeout=20
        )

        print("Status code:", response.status_code)
        print("Response:", response.text[:500])

    except requests.RequestException as e:
        print("Error:", e)
