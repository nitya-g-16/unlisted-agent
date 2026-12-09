import json

from tools.data import (
    get_hpd_violations,
    get_hpd_complaints,
    get_bedbug_history,
    get_dob_violations,
    get_housing_litigation,
    get_311_requests,
    get_neighborhood_complaints
)

from tools.analytics import (
    summarize_hpd_violations,
    summarize_hpd_complaints,
    summarize_bedbugs,
    summarize_dob,
    summarize_litigation,
    summarize_311,
    match_311_hpd
)

BIN = "1055703"
BUILDING_ID = "37765"

violations = get_hpd_violations(BIN)
complaints = get_hpd_complaints(BUILDING_ID)
bedbugs = get_bedbug_history(BIN)
dob = get_dob_violations(BIN)
litigation = get_housing_litigation(BUILDING_ID)

property_311 = get_311_requests(
    "72 WEST 108 STREET",
    "MANHATTAN"
)

neighborhood = get_neighborhood_complaints(
    40.800169,
    -73.961529
)

results = {
    "housing_violations": summarize_hpd_violations(
        violations, apartment="2C"
    ),
    "housing_complaints": summarize_hpd_complaints(
        complaints
    ),
    "bedbugs": summarize_bedbugs(bedbugs),
    "dob": summarize_dob(dob),
    "litigation": summarize_litigation(litigation),
    "property_311": summarize_311(property_311),
    "neighborhood": summarize_311(neighborhood),
    "cross_source_matches": match_311_hpd(
        property_311, complaints
    )
}

with open("analytics_output.json", "w") as file:
    json.dump(results, file, indent=2)

print("HPD violations:")
print("Total:", results["housing_violations"]["total_violations"])
print("Open:", results["housing_violations"]["open_violations"])
print("Closed:", results["housing_violations"]["closed_violations"])
print("Open by class:", results["housing_violations"]["open_by_class"])

print("\nHPD complaints:")
print("Problems:", results["housing_complaints"]["total_reported_problems"])
print("Unique complaints:", results["housing_complaints"]["unique_complaints"])

print("\nBedbugs:")
print("Reporting periods:", results["bedbugs"]["unique_reporting_periods"])
print("Latest filing:", results["bedbugs"]["latest_filing"])

print("\nDOB violations:")
print(results["dob"]["categories"])

print("\nLitigation:")
print(results["litigation"]["case_types"])

print("\nNeighborhood:")
print("Total:", results["neighborhood"]["total_requests"])
print("Noise:", results["neighborhood"]["noise_requests"])
print("Noise percentage:", results["neighborhood"]["noise_percentage"])
print("Nighttime noise:", results["neighborhood"]["nighttime_noise_requests"])

print("\nCross-source matching:")
print(results["cross_source_matches"]["matched_311_requests"])

print("\nFull results saved to analytics_output.json")