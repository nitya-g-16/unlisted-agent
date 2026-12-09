import json

from agents.news_researcher import analyze_news


with open("news_output.json") as file:
    search_result = json.load(file)


result = analyze_news(
    search_result=search_result,
    address="72 WEST 108 STREET",
    borough="Manhattan",
    owner_company="72 WEST 108TH ASSOCIATES LLC",
    head_officer="Steve Croman",
    management_company="Centennial Property NY"
)


print("\n=== NEWS RESEARCH AGENT ===\n")

print("Status:", result["status"])

print("\nSUMMARY")
print(result["summary"])

print("\nFINDINGS:", len(result["findings"]))

for finding in result["findings"]:

    print("\n" + "=" * 70)

    print("Headline:", finding["headline"])
    print("Scope:", finding["scope"])
    print("Entity:", finding["matched_entity"])
    print("Event type:", finding["event_type"])
    print("Date:", finding["event_date"])

    print("\nSummary:")
    print(finding["summary"])

    print("\nRelevance:")
    print(finding["relevance_explanation"])

    print("\nSources:")

    for source in finding["sources"]:
        print("-", source["title"])
        print(" ", source["url"])


print("\nLIMITATIONS")

for limitation in result["limitations"]:
    print("-", limitation)

print("\nErrors:", result["errors"])


with open("news_research_output.json", "w") as file:
    json.dump(result, file, indent=2)

print("\nSaved to news_research_output.json")