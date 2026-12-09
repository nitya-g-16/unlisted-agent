import json

from agents.pipeline import run_pipeline


question = input("Enter a research question: ")

result = run_pipeline(question)

print("\n" + "=" * 60)

print("Research status:", result["status"])

if result["status"] == "clarification_required":

    print(result["question"])

elif result["status"] == "failed":

    print("Research failed.")

else:

    print("Report status:", result["report_status"])
    print("Critic approved:", result["critic_approved"])
    print("Revisions:", result["revision_count"])
    print("Tools used:", result["total_tools_used"])

    print(
        "Total execution time:",
        result["total_elapsed_seconds"],
        "seconds"
    )

    for i, review in enumerate(
        result["critic_reviews"], start=1
    ):

        print(f"\nCRITIC REVIEW {i}")

        print(json.dumps(review, indent=2))

    if result.get("report_warning"):
        print(result["report_warning"])

    print("\n" + "=" * 60)
    print("FINAL REPORT")
    print("=" * 60)

    print(result["report"])

with open("pipeline_output.json", "w") as file:

    json.dump(
        result,
        file,
        indent=2,
        default=str
    )

print("\nResults saved to pipeline_output.json")