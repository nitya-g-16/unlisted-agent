import json

from tools.property import resolve_property
from tools.data import get_registration_contacts
from agents.news_integration import (
    extract_registered_entities,
    run_news_investigation
)


context = resolve_property(
    "72 W 108th St, Manhattan"
)

print("\n=== PROPERTY ===\n")

print(context.model_dump_json(indent=2))


contacts = get_registration_contacts(
    context.registration_id
)

ownership_result = {
    "research_area": "ownership",
    "status": "complete",
    "evidence": {
        "get_management_contacts": contacts
    },
    "errors": []
}


print("\n=== REGISTERED ENTITIES ===\n")

entities = extract_registered_entities(
    ownership_result["evidence"]
)

print(json.dumps(entities, indent=2))


print("\n=== RUNNING NEWS INTEGRATION ===\n")

result = run_news_investigation(
    context=context,
    ownership_result=ownership_result
)


print("\n=== INTEGRATION RESULT ===\n")

print(json.dumps(result, indent=2, default=str))


with open("news_integration_output.json", "w") as file:

    json.dump(
        result,
        file,
        indent=2,
        default=str
    )