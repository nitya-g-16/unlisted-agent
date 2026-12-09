import json

from agents.router import create_research_plan
from tools.property import resolve_property
from agents.researcher import run_researcher


question = (
    "Does apartment 2C at 72 W 108th St, "
    "Manhattan have pest problems?"
)

print("Creating research plan...")

plan = create_research_plan(question)

print(plan.model_dump_json(indent=2))

if plan.clarification_needed:
    raise SystemExit(plan.clarification_question)

print("\nResolving property...")

context = resolve_property(
    plan.address,
    plan.apartment
)

print("\nRunning research agents...")

results = []

for area in plan.research_areas:

    result = run_researcher(
        area=area,
        question=question,
        context=context,
        plan=plan
    )

    results.append(result)

    print("\nResearch area:", area)
    print("Status:", result["status"])
    print("Tools used:", list(result["evidence"]))
    print("Summary:", result["summary"])
    print("Errors:", result["errors"])

with open("research_output.json", "w") as file:
    json.dump(results, file, indent=2, default=str)

print("\nFull evidence saved to research_output.json")