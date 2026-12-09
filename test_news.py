import json

from tools.news import search_property_news

result = search_property_news(
    address="72 WEST 108 STREET",
    borough="Manhattan",
    owner_company="72 WEST 108TH ASSOCIATES LLC",
    head_officer="Steve Croman",
    management_company="Centennial Property NY"
)

print("\n=== NEWS RESEARCH RESULTS ===\n")

print("Status:", result["status"])
print("Searches:", result["search_count"])
print("Articles:", result["article_count"])

for article in result["articles"]:
    print("\n" + "=" * 70)
    print("Source ID:", article["source_id"])
    print("Title:", article["title"])
    print("URL:", article["url"])
    print("Score:", article["score"])
    print("Matched queries:", article["matched_queries"])
    print("Content:", article["content"])

print("\nErrors:", result["errors"])

with open("news_output.json", "w") as file:
    json.dump(result, file, indent=2)

print("\nSaved to news_output.json")