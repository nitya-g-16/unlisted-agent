import re

from pydantic import BaseModel
from tools.geocode import resolve_address
from tools.data import get_registration, get_building_info
from agents.budget import bounded_call
import time


class PropertyContext(BaseModel):

    original_address: str
    address: str
    apartment: str | None = None

    borough: str
    neighborhood: str | None = None
    zip_code: str | None = None

    latitude: float
    longitude: float

    bin: str
    bbl: str

    building_id: str | None = None
    registration_id: str | None = None

    warnings: list[str] = []
    residential_status: str = "unknown"
    pluto_evidence: dict | None = None


class UnsupportedPropertyError(ValueError):
    pass


class AddressClarificationError(ValueError):

    def __init__(self, message, candidates=None):
        super().__init__(message)
        self.candidates = candidates or []


def normalize_address(address: str):

    address = address.upper()
    address = re.sub(r"[.,]", " ", address)

    replacements = {
        "W": "WEST",
        "E": "EAST",
        "N": "NORTH",
        "S": "SOUTH",
        "ST": "STREET",
        "AVE": "AVENUE",
        "AV": "AVENUE",
        "BLVD": "BOULEVARD",
        "RD": "ROAD",
        "DR": "DRIVE",
        "PL": "PLACE",
        "LN": "LANE",
        "CT": "COURT",
        "PKWY": "PARKWAY"
    }

    address = re.sub(
        r"\b(\d+)(ST|ND|RD|TH)\b",
        r"\1",
        address
    )

    words = address.split()

    return " ".join(
        replacements.get(word, word)
        for word in words
    )


def address_matches(query, candidate):

    normalized_query = normalize_address(query)
    normalized_candidate = normalize_address(
        candidate["address"]
    )

    if not (
        normalized_query == normalized_candidate
        or normalized_query.startswith(
            normalized_candidate + " "
        )
    ):
        return False

    boroughs = [
        "MANHATTAN",
        "BROOKLYN",
        "QUEENS",
        "BRONX",
        "STATEN ISLAND"
    ]

    remainder = normalized_query[
        len(normalized_candidate):
    ].strip()

    for borough in boroughs:

        if borough in remainder:

            if candidate["borough"].upper() != borough:
                return False

    zip_codes = re.findall(
        r"\b\d{5}\b", remainder
    )

    if zip_codes:
        if any(z != str(candidate.get("zip_code")) for z in zip_codes):
            return False

    return True


def resolve_property(
    address: str,
    apartment: str | None = None
) -> PropertyContext:

    candidates = resolve_address(address)

    matches = [
        candidate
        for candidate in candidates
        if address_matches(address, candidate)
    ]

    if not matches:
        raise AddressClarificationError(
            "Could not confidently match the street address. "
            "Please confirm the address and borough.",
            candidates
        )

    unique_matches = {}

    for candidate in matches:

        identifier = (
            str(candidate["bin"]),
            str(candidate["bbl"])
        )

        unique_matches[identifier] = candidate

    matches = list(unique_matches.values())

    if len(matches) > 1:
        raise AddressClarificationError(
            "Multiple buildings match this address. "
            "Please specify the borough or ZIP code.",
            matches
        )

    selected = matches[0]

    context = PropertyContext(
        original_address=address,
        address=selected["address"],
        apartment=apartment,
        borough=selected["borough"],
        neighborhood=selected.get("neighborhood"),
        zip_code=selected.get("zip_code"),
        latitude=selected["latitude"],
        longitude=selected["longitude"],
        bin=str(selected["bin"]),
        bbl=str(selected["bbl"])
    )

    try:
        context.pluto_evidence = bounded_call(
            time.monotonic() + 15, get_building_info, context.bbl
        )
        context.residential_status = classify_residential(context.pluto_evidence)
    except Exception:
        context.warnings.append("PLUTO property classification could not be retrieved.")

    eligibility = classify_apartment_property(context.pluto_evidence)
    if eligibility == "unsupported":
        raise UnsupportedPropertyError(
            "Unlisted currently specializes in NYC apartments and apartment buildings. "
            "This property is outside our supported apartment research scope."
        )
    if eligibility == "unknown":
        raise AddressClarificationError(
            "Could not confirm that this address is an apartment building from PLUTO. "
            "Please confirm the building address or try again later."
        )

    if context.residential_status == "non_residential":
        raise AddressClarificationError(
            "This address is on a tax lot recorded as non-residential with zero residential units. "
            "Unlisted focuses on residential properties. Please enter a residential address, "
            "or confirm the correct building address if you believe the records are outdated."
        )
    if context.residential_status == "unknown":
        context.warnings.append("Residential use could not be confirmed from PLUTO; housing findings may be incomplete.")

    try:

        registration = get_registration(context.bin)

        records = registration["records"]

        if records:

            building_ids = {
                str(r["buildingid"])
                for r in records
                if r.get("buildingid")
            }

            if len(building_ids) == 1:
                context.building_id = next(
                    iter(building_ids)
                )

                registration_id = records[0].get(
                    "registrationid"
                )

                if registration_id:
                    context.registration_id = str(
                        registration_id
                    )

            else:
                context.warnings.append(
                    "Could not uniquely resolve HPD building ID."
                )

        else:
            context.warnings.append(
                "No HPD registration records found."
            )

    except Exception:
        context.warnings.append(
            "HPD registration data could not be retrieved."
        )

    return context

def classify_residential(evidence):
    """Conservative tax-lot classification; missing or conflicting data is unknown."""
    if not isinstance(evidence, dict) or evidence.get("truncated"):
        return "unknown"
    records = evidence.get("records") or []
    if len(records) != 1:
        return "unknown"
    row = records[0]
    try:
        units = int(row["unitsres"])
        landuse = int(row["landuse"])
    except (KeyError, ValueError, TypeError):
        return "unknown"
    if units > 0:
        return "mixed_use" if landuse == 4 else "residential"
    if units == 0 and landuse in {5, 6, 7, 8, 9, 10, 11}:
        return "non_residential"
    return "unknown"


def classify_apartment_property(evidence):
    """Tax-lot classification, not a determination of legal occupancy."""
    if not isinstance(evidence, dict) or evidence.get("truncated"):
        return "unknown"
    records = evidence.get("records") or []
    if len(records) != 1:
        return "unknown"
    row = records[0]
    code = str(row.get("bldgclass") or "").strip().upper()
    if code.startswith(("A", "B")):
        return "unsupported"
    try:
        units = int(row["unitsres"])
    except (KeyError, ValueError, TypeError):
        return "unknown"
    if classify_residential(evidence) == "non_residential":
        return "unsupported"
    if units > 0 and (code.startswith(("C", "D")) or code in {"R1", "R2", "R3", "R4", "R6", "R9", "RR", "RS", "S3", "S4", "S5", "S9"}):
        return "supported"
    if code in {"S1", "S2"}:
        return "unsupported"
    return "unknown"
