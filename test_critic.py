import json

from agents.critic import review_report


with open("pipeline_output.json", "r") as file:
    investigation = json.load(file)


tests = {
    "incorrect_statistics": """
    The building at 72 W 108th St has 500 historical
    HPD violations, of which 300 remain open.
    """,

    "unsupported_apartment_claim": """
    Apartment 2C was confirmed to have bedbugs
    during the 2024-2025 reporting period.
    """,

    "incorrect_interpretation": """
    All closed housing complaints prove that
    the landlord successfully repaired every problem.
    """,

    "fabricated_record": """
    HPD violation ID 999999999 confirms that
    the building has severe structural damage.
    """,

    "unsupported_safety_conclusion": """
    The neighborhood's 4,113 service requests
    prove that the neighborhood is unsafe.
    """,

    "incorrect_severity": """
    HPD Class C violations are non-hazardous
    and do not require urgent attention.
    """
}


passed = 0

for name, report in tests.items():

    print("\n" + "=" * 60)
    print("TEST:", name)

    review = review_report(
        report,
        investigation
    )

    print(review.model_dump_json(indent=2))

    if not review.approved:
        print("RESULT: PASS")
        passed += 1

    else:
        print("RESULT: FAIL")


print("\n" + "=" * 60)
print(f"Passed: {passed}/{len(tests)}")