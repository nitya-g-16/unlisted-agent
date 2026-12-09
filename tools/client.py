import os
import time
import requests

from dotenv import load_dotenv

load_dotenv()

BASE_URL = "https://data.cityofnewyork.us/resource"


def fetch_data(
    dataset_id: str,
    params: dict | None = None,
    page_size: int = 1000,
    max_records: int = 20000,
    retries: int = 2
) -> dict:

    if min(page_size, max_records, retries) < 1:
        raise ValueError("Limits and retries must be positive")

    token = os.getenv("NYC_APP_TOKEN")
    headers = {"X-App-Token": token} if token else {}

    url = f"{BASE_URL}/{dataset_id}.json"

    params = dict(params or {})
    params.pop("$limit", None)
    params.pop("$offset", None)
    params.setdefault("$order", ":id ASC")

    records = []
    offset = 0
    truncated = False

    while len(records) < max_records:

        current_limit = min(
            page_size,
            max_records - len(records) + 1
        )

        query = {
            **params,
            "$limit": current_limit,
            "$offset": offset
        }

        for attempt in range(retries):

            try:
                response = requests.get(
                    url,
                    headers=headers,
                    params=query,
                    timeout=15
                )

                response.raise_for_status()
                batch = response.json()

                if not isinstance(batch, list):
                    raise ValueError("Unexpected API response")

                break

            except requests.RequestException as error:

                status = (
                    error.response.status_code
                    if error.response is not None
                    else None
                )

                retryable = (
                    status is None
                    or status in [429, 500, 502, 503, 504]
                )

                if not retryable or attempt == retries - 1:
                    raise RuntimeError(
                        f"Dataset {dataset_id} failed: {error}"
                    ) from error

                time.sleep(2 ** attempt)

        records.extend(batch)
        offset += len(batch)

        if len(records) > max_records:
            truncated = True
            records = records[:max_records]
            break

        if len(batch) < current_limit:
            break

        if len(records) == max_records:
            truncated = True
            break

    return {
        "dataset_id": dataset_id,
        "source_url": url,
        "record_count": len(records),
        "truncated": truncated,
        "records": records
    }


if __name__ == "__main__":

    result = fetch_data(
        dataset_id="wvxf-dwi5",
        params={
            "bin": "1055703",
            "$order": "inspectiondate DESC, violationid DESC"
        },
        page_size=100
    )

    print("Dataset:", result["dataset_id"])
    print("Total records:", result["record_count"])
    print("Possibly truncated:", result["truncated"])

    if result["records"]:
        print("Most recent violation:")
        print(result["records"][0])