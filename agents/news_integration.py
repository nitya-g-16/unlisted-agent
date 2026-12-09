import traceback

from agents.news_researcher import run_news_researcher
from tools.data import get_registration_contacts


def extract_registered_entities(evidence):

    contacts = evidence.get(
        "get_management_contacts", {}
    ).get("records", [])

    entities = {
        "owner_company": None,
        "head_officer": None,
        "management_company": None
    }

    for contact in contacts:

        role = str(
            contact.get("type") or ""
        ).strip().lower()

        corporation = str(
            contact.get("corporationname") or ""
        ).strip()

        person = " ".join(
            str(contact.get(key) or "").strip()
            for key in ["firstname", "lastname"]
        ).strip()

        if role == "corporateowner" and corporation:

            entities["owner_company"] = corporation

        elif role == "headofficer" and person:

            entities["head_officer"] = person

        elif role == "agent" and corporation:

            entities["management_company"] = corporation

    return entities


def run_news_investigation(context, ownership_result):

    try:

        evidence = ownership_result.get(
            "evidence", {}
        )

        # Retrieve registration contacts if the ownership
        # researcher did not already retrieve them.

        if (
            not evidence.get("get_management_contacts")
            and context.registration_id
        ):

            try:

                evidence["get_management_contacts"] = (
                    get_registration_contacts(
                        context.registration_id
                    )
                )

            except Exception as error:

                print(
                    "[news] Registration contacts failed: "
                    f"{type(error).__name__}",
                    flush=True
                )

        # Extract registered entities.

        entities = extract_registered_entities(evidence)

        print(
            f"[news] Property: {context.address}",
            flush=True
        )

        print(
            f"[news] Registered entities: {entities}",
            flush=True
        )

        # Run external news research.

        result = run_news_researcher(
            address=context.address,
            borough=context.borough,
            **entities
        )

        result["registered_entities"] = entities
        result.setdefault("limitations", [])

        if not all(entities.values()):

            result["limitations"].append(
                "Some registered ownership or management "
                "entities were unavailable for searching."
            )

            if result["status"] == "complete":

                result["status"] = "partial"

        print(
            f"[news] Status: {result['status']}",
            flush=True
        )

        print(
            "[news] Findings: "
            f"{len(result.get('findings', []))}",
            flush=True
        )

        return {
            "research_area": "news",
            "status": result["status"],
            "summary": result["summary"],
            "evidence": {
                "get_property_news": result
            },
            "activity": [],
            "errors": result.get("errors", [])
        }

    except Exception as error:

        print(
            f"[news] {type(error).__name__}: {error}",
            flush=True
        )

        traceback.print_exc()

        return {
            "research_area": "news",
            "status": "failed",
            "summary": "News research was unavailable.",
            "evidence": {
                "get_property_news": {
                    "status": "failed",
                    "summary": (
                        "News research was unavailable. "
                        "This does not indicate an absence "
                        "of relevant coverage."
                    ),
                    "findings": [],
                    "sources": [],
                    "limitations": [
                        "External news research could not "
                        "be completed."
                    ]
                }
            },
            "activity": [],
            "errors": [
                {
                    "error": "News research failed.",
                    "error_type": type(error).__name__
                }
            ]
        }