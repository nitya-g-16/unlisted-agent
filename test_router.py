from agents.router import create_research_plan

questions = [
    "Tell me everything about 72 W 108th St, Manhattan.",

    "Does apartment 2C at 72 W 108th St have pest problems?",

    "How noisy is the neighborhood around 72 W 108th St?",

    "Who owns 72 W 108th St and have there been lawsuits?",

    "Does my apartment have bedbugs?"
]

for question in questions:

    print("\n" + "=" * 60)
    print("QUESTION:", question)

    try:
        plan = create_research_plan(question)
        print(plan.model_dump_json(indent=2))

    except Exception as error:
        print("FAILED:", error)