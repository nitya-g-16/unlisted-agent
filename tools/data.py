from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from tools.client import fetch_data


def get_hpd_violations(bin_number: str):
    return fetch_data(
        "wvxf-dwi5",
        {
            "bin": bin_number,
            "$order": "inspectiondate DESC, violationid DESC"
        }
    )


def get_dob_violations(bin_number: str):
    return fetch_data(
        "3h2n-5cm9",
        {
            "bin": bin_number,
            "$order": "issue_date DESC, isn_dob_bis_viol DESC"
        }
    )


def get_bedbug_history(bin_number: str):
    return fetch_data(
        "wz6d-d3jb",
        {
            "bin": bin_number,
            "$order": "filing_date DESC, :id DESC"
        }
    )


def get_building_info(bbl: str):
    return fetch_data(
        "64uk-42ks",
        {"bbl": bbl}
    )


def get_hpd_complaints(building_id: str):
    return fetch_data(
        "ygpa-z7cr",
        {
            "building_id": building_id,
            "$order": "received_date DESC, problem_id DESC"
        }
    )


def get_housing_litigation(building_id: str):
    return fetch_data(
        "59kj-x8nc",
        {
            "buildingid": building_id,
            "$order": "caseopendate DESC, litigationid DESC"
        }
    )


def get_registration(bin_number: str):
    return fetch_data(
        "tesw-yqqr",
        {
            "bin": bin_number,
            "$order": "lastregistrationdate DESC, registrationid DESC"
        }
    )


def get_registration_contacts(registration_id: str):
    return fetch_data(
        "feu5-w2e2",
        {
            "registrationid": registration_id,
            "$order": "registrationcontactid ASC"
        }
    )


def get_311_requests(address: str, borough: str):
    return fetch_data(
        "erm2-nwe9",
        {
            "incident_address": address.upper(),
            "borough": borough.upper(),
            "$order": "created_date DESC, unique_key DESC"
        }
    )


def get_neighborhood_complaints(
    latitude: float,
    longitude: float,
    radius: int = 250,
    days: int = 365
):
    if not 1 <= radius <= 1000:
        raise ValueError("Radius must be between 1 and 1000 meters")

    if not 1 <= days <= 365:
        raise ValueError("Days must be between 1 and 365")

    if not (
        40.49 <= latitude <= 40.92
        and -74.27 <= longitude <= -73.65
    ):
        raise ValueError("Location must be within NYC bounds")

    start_date = (
        datetime.now(ZoneInfo("America/New_York"))
        - timedelta(days=days)
    ).strftime("%Y-%m-%dT00:00:00")

    where = (
        f"within_circle(location, {latitude}, "
        f"{longitude}, {radius}) "
        f"AND created_date >= '{start_date}'"
    )

    return fetch_data(
        "erm2-nwe9",
        {
            "$where": where,
            "$order": "created_date DESC, unique_key DESC"
        }
    )