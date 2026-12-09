from tools import data
from tools import analytics


TOOL_DEFINITIONS = {
    "housing": {
        "get_housing_violations": (
            "Retrieve historical and open HPD housing "
            "violations, severity classes, and apartment-specific findings."
        ),
        "get_housing_complaints": (
            "Retrieve housing complaints, reported problems, "
            "inspection outcomes, and maintenance history."
        ),
        "get_building_violations": (
            "Retrieve Department of Buildings violations "
            "and their recorded dispositions."
        ),
        "get_bedbugs": (
            "Retrieve annual owner-reported bedbug infestation, "
            "eradication, and reinfestation history."
        )
    },

    "neighborhood": {
        "get_property_complaints": (
            "Retrieve 311 service requests matching the "
            "target property's street address."
        ),
        "get_neighborhood_complaints": (
            "Retrieve nearby 311 complaint statistics, "
            "noise patterns, nighttime requests, and monthly trends."
        )
    },

    "ownership": {
        "get_property_characteristics": (
            "Retrieve PLUTO tax lot characteristics, including "
            "construction year, residential units, and recorded owner."
        ),
        "get_property_registration": (
            "Retrieve HPD property registration records "
            "and registration dates."
        ),
        "get_management_contacts": (
            "Retrieve registered corporate ownership "
            "and property management information."
        ),
        "get_litigation": (
            "Retrieve HPD housing litigation history, "
            "case types, statuses, and recorded judgments."
        )
    }
}


def get_tool_schemas(area):

    return [
        {
            "type": "function",
            "function": {
                "name": name,
                "description": description,
                "parameters": {
                    "type": "object",
                    "properties": {},
                    "required": []
                }
            }
        }
        for name, description
        in TOOL_DEFINITIONS[area].items()
    ]


def require_identifier(value, name):

    if not value:
        raise ValueError(f"{name} is unavailable.")

    return value


def execute_tool(name, context, plan):

    if name == "get_housing_violations":

        return analytics.summarize_hpd_violations(
            data.get_hpd_violations(context.bin),
            apartment=context.apartment
        )

    if name == "get_housing_complaints":

        building_id = require_identifier(
            context.building_id, "HPD building ID"
        )

        return analytics.summarize_hpd_complaints(
            data.get_hpd_complaints(building_id)
        )

    if name == "get_building_violations":

        return analytics.summarize_dob(
            data.get_dob_violations(context.bin)
        )

    if name == "get_bedbugs":

        return analytics.summarize_bedbugs(
            data.get_bedbug_history(context.bin)
        )

    if name == "get_property_complaints":

        return analytics.summarize_311(
            data.get_311_requests(
                context.address,
                context.borough
            )
        )

    if name == "get_neighborhood_complaints":

        result = analytics.summarize_311(
            data.get_neighborhood_complaints(
                context.latitude,
                context.longitude,
                radius=plan.radius_meters,
                days=plan.lookback_days
            )
        )

        result["radius_meters"] = plan.radius_meters
        result["lookback_days"] = plan.lookback_days

        return result

    if name == "get_property_characteristics":

        return context.pluto_evidence if context.pluto_evidence is not None else data.get_building_info(context.bbl)

    if name == "get_property_registration":

        return data.get_registration(context.bin)

    if name == "get_management_contacts":

        registration_id = require_identifier(
            context.registration_id,
            "Registration ID"
        )

        return data.get_registration_contacts(
            registration_id
        )

    if name == "get_litigation":

        building_id = require_identifier(
            context.building_id, "HPD building ID"
        )

        return analytics.summarize_litigation(
            data.get_housing_litigation(building_id)
        )

    raise ValueError(f"Unknown tool: {name}")