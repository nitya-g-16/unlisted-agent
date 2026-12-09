import json

from agents.orchestrator import run_investigation


question = input("Enter a research question: ")

result = run_investigation(question)

print("\n" + "=" * 60)

print("STATUS:", result["status"])

if result["status"] == "clarification_required":

    print(result["question"])

else:

    print(
        "Execution time:",
        result["elapsed_seconds"],
        "seconds"
    )

    print(
        "Tools successfully executed:",
        result["total_tools_used"]
    )

    for research in result["research_results"]:

        print("\n" + "=" * 60)

        print("AREA:", research["research_area"])
        print("STATUS:", research["status"])
        print("TOOLS:", list(research["evidence"]))
        print("SUMMARY:", research["summary"])
        print("ERRORS:", research["errors"])

with open("investigation_output.json", "w") as file:

    json.dump(
        result,
        file,
        indent=2,
        default=str
    )

print("\nResults saved to investigation_output.json")