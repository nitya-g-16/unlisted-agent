from tools.data import (
    get_hpd_violations,
    get_dob_violations,
    get_bedbug_history,
    get_building_info,
    get_hpd_complaints,
    get_housing_litigation,
    get_registration,
    get_registration_contacts,
    get_311_requests,
    get_neighborhood_complaints
)

BIN = "1055703"
BBL = "1018430060"
BUILDING_ID = "37765"
REGISTRATION_ID = "128948"

tests = {
    "HPD violations": lambda: get_hpd_violations(BIN),
    "DOB violations": lambda: get_dob_violations(BIN),
    "Bedbugs": lambda: get_bedbug_history(BIN),
    "PLUTO": lambda: get_building_info(BBL),
    "HPD complaints": lambda: get_hpd_complaints(BUILDING_ID),
    "Litigation": lambda: get_housing_litigation(BUILDING_ID),
    "Registration": lambda: get_registration(BIN),
    "Registration contacts": lambda: get_registration_contacts(
        REGISTRATION_ID
    ),
    "Property 311": lambda: get_311_requests(
        "72 WEST 108 STREET", "MANHATTAN"
    ),
    "Neighborhood 311": lambda: get_neighborhood_complaints(
        40.800169, -73.961529
    )
}

for name, function in tests.items():

    try:
        result = function()

        print(
            f"{name}: "
            f"{result['record_count']} records | "
            f"Truncated: {result['truncated']}"
        )

    except Exception as error:
        print(f"{name}: FAILED — {error}")