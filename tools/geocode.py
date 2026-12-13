import requests
import os
from dotenv import load_dotenv

load_dotenv()
import json
import re

GEOCODE_URL = "https://geosearch.planninglabs.nyc/v2/search"


def _geosearch(address: str):
    response = requests.get(
        GEOCODE_URL,
        params={
            "text": address,
            "size": 5
        },
        timeout=12
    )

    response.raise_for_status()

    features = response.json().get("features", [])

    if not features:
        raise ValueError("No matching NYC address found.")

    house_number = re.match(r"^\s*(\d+(?:-\d+)?[A-Za-z]?)\s", address)

    if not house_number:
        raise ValueError("Please provide a complete street address.")

    candidates = []

    for feature in features:
        props = feature["properties"]

        if props.get("housenumber") != house_number.group(1):
            continue

        pad = props.get("addendum", {}).get("pad", {})

        if not pad.get("bin") or not pad.get("bbl"):
            continue

        longitude, latitude = feature["geometry"]["coordinates"]

        candidates.append({
            "address": props.get("name"),
            "house_number": props.get("housenumber"),
            "street": props.get("street"),
            "borough": props.get("borough"),
            "neighborhood": props.get("neighbourhood"),
            "zip_code": props.get("postalcode"),
            "latitude": latitude,
            "longitude": longitude,
            "bin": pad.get("bin"),
            "bbl": pad.get("bbl"),
            "confidence": props.get("confidence"),
            "match_type": props.get("match_type")
        })

    if not candidates:
        raise ValueError("No matching building found.")

    return candidates


GEOCLIENT_URL = "https://api.nyc.gov/geoclient/v2/search"


def _geoclient(address):
    key = os.getenv("GEOCLIENT_API_KEY")
    if not key:
        raise RuntimeError("GeoClient key is not configured.")
    response = requests.get(
        GEOCLIENT_URL,
        params={"input": address, "returnPossiblesWithExact": "true", "similarNamesDistance": 0},
        headers={"Ocp-Apim-Subscription-Key": key},
        timeout=12,
        allow_redirects=False,
    )
    if response.status_code != 200:
        raise RuntimeError(f"GeoClient HTTP {response.status_code}")
    candidates = []
    for item in response.json().get("results", []):
        if item.get("status") not in {"EXACT_MATCH", "POSSIBLE_MATCH"}:
            continue
        r = item.get("response", {})
        house = str(r.get("houseNumber", "")).strip()
        street = str(r.get("firstStreetNameNormalized") or r.get("streetName") or "").strip()
        borough = str(r.get("firstBoroughName") or r.get("boroughName") or "").strip().title()
        bin_ = str(r.get("buildingIdentificationNumber", ""))
        bbl = str(r.get("bbl", ""))
        if not (house and street and borough in {"Manhattan", "Bronx", "Brooklyn", "Queens", "Staten Island"} and re.fullmatch(r"[1-5]\d{6}", bin_) and re.fullmatch(r"[1-5]\d{9}", bbl)):
            continue
        try:
            lat, lon = float(r["latitude"]), float(r["longitude"])
        except (KeyError, ValueError, TypeError):
            continue
        if not (40.4 < lat < 41 and -74.3 < lon < -73.6):
            continue
        candidates.append(dict(address=f"{house} {street}", house_number=house, street=street,
            borough=borough, neighborhood=None, zip_code=str(r.get("zipCode") or "") or None,
            latitude=lat, longitude=lon, bin=bin_, bbl=bbl, confidence=None,
            match_type=item.get("status")))
    if not candidates:
        raise ValueError("GeoClient returned no verifiable building match.")
    return candidates


def resolve_address(address: str):
    if not re.match(r"^\s*\d+(?:-\d+)?[A-Za-z]?\s", address):
        raise ValueError("Unlisted investigates residential buildings only. Please enter a complete residential street address, including the building number, rather than an intersection or landmark.")
    try:
        return _geosearch(address)
    except (requests.RequestException, requests.exceptions.JSONDecodeError, KeyError, TypeError) as exc:
        if isinstance(exc, requests.HTTPError) and exc.response is not None:
            if exc.response.status_code < 500 and exc.response.status_code not in (401, 403, 408, 429):
                raise
        print("[geocode] GeoSearch service failure; trying GeoClient", flush=True)
        try:
            result = _geoclient(address)
        except Exception as fallback_error:
            print(f"[geocode] GeoClient failed: {type(fallback_error).__name__}", flush=True)
            raise ValueError("Address services are temporarily unavailable or could not verify this address. Please try again or specify the borough and ZIP code.") from None
        print("[geocode] GeoClient fallback returned candidates", flush=True)
        return result


if __name__ == "__main__":
    address = input("Enter an NYC address: ")
    result = resolve_address(address)

    print(json.dumps(result, indent=2))