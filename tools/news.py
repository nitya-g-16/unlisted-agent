import os
import re
from urllib.parse import urlparse, unquote
from concurrent.futures import ThreadPoolExecutor, as_completed

from dotenv import load_dotenv
from tavily import TavilyClient

load_dotenv()

EXCLUDED_DOMAINS = {
    "streeteasy.com",
    "cityrealty.com",
    "zillow.com",
    "apartments.com",
    "realtor.com",
    "corcoran.com",
    "mapquest.com",
    "yelp.com",
    "transparentcity.herokuapp.com",
    "transparentcity.co",
    "wikipedia.org",
    "trulia.com",
    "rent.com",
    "renthistory.org",
    "youtube.com", "youtu.be", "docketalarm.com",
    "trellis.law", "scribd.com", "vimeo.com"
}


def normalize_address(address):
    address = re.sub(
        r"\b(\d+)(ST|ND|RD|TH)\b",
        r"\1",
        address,
        flags=re.IGNORECASE
    )

    return address.strip()


def build_search_queries(
    address,
    borough,
    owner_company=None,
    head_officer=None,
    management_company=None
):
    queries = []

    address = normalize_address(address)

    queries.append({
        "category": "property",
        "entity": address,
        "query": (
            f'"{address}" {borough} NYC '
            "news tenants housing court enforcement"
        )
    })

    if owner_company:
        queries.append({
            "category": "ownership_company",
            "entity": owner_company,
            "query": (
                f'"{owner_company}" New York '
                "housing tenants court news"
            )
        })

    if head_officer:
        queries.append({
            "category": "head_officer",
            "entity": head_officer,
            "query": (
                f'"{head_officer}" NYC landlord '
                "news housing tenants"
            )
        })

    if management_company:
        queries.append({
            "category": "management_company",
            "entity": management_company,
            "query": (
                f'"{management_company}" New York '
                "landlord housing news enforcement"
            )
        })

    return queries


def is_excluded(url):
    parsed = urlparse(url)
    domain = (parsed.hostname or "").lower()
    path = unquote(parsed.path).lower()
    if not domain or re.search(r"\.(?:pdf|docx?|tiff?)(?:$|/)", path):
        return True
    if re.search(r"(?:viewdocument|documentlist|/documents?/|/filings?/|/download/|/system/files/)", path):
        return True
    if re.search(r"(?:pdf|documentid|docid|fileid|download)=", unquote(parsed.query), re.I):
        return True
    if re.search(r"/(?:apartment-for-rent|apartments-for-rent|rentals|listings|for-rent)(?:/|$)", parsed.path, re.I):
        return True

    return any(
        domain == excluded
        or domain.endswith("." + excluded)
        for excluded in EXCLUDED_DOMAINS
    )


def search_single_query(search):
    client = TavilyClient(
        api_key=os.environ["TAVILY_API_KEY"]
    )

    response = client.search(
        query=search["query"],
        search_depth="basic",
        topic="general",
        max_results=7,
        include_answer=False,
        include_raw_content=False,
        exclude_domains=sorted(EXCLUDED_DOMAINS),
        auto_parameters=False,
        timeout=20
    )

    results = []

    for result in response.get("results", []):
        url = result.get("url", "")
        score = result.get("score", 0) or 0

        if urlparse(url).scheme not in {"http", "https"}:
            continue

        if not url or is_excluded(url):
            continue

        if score < 0.35:
            continue

        results.append({
            "title": result.get("title", ""),
            "url": url,
            "content": result.get("content", ""),
            "score": score,
            "published_date": result.get("published_date"),
            "domain": urlparse(url).netloc,
            "matched_queries": [{
                "category": search["category"],
                "entity": search["entity"]
            }]
        })

    return results


def search_property_news(
    address,
    borough,
    owner_company=None,
    head_officer=None,
    management_company=None
):
    if not os.getenv("TAVILY_API_KEY"):
        raise RuntimeError("TAVILY_API_KEY is missing")

    queries = build_search_queries(
        address=address,
        borough=borough,
        owner_company=owner_company,
        head_officer=head_officer,
        management_company=management_company
    )

    articles = {}
    errors = []

    with ThreadPoolExecutor(max_workers=4) as executor:
        futures = {
            executor.submit(search_single_query, query): query
            for query in queries
        }

        for future in as_completed(futures):
            query = futures[future]

            try:
                results = future.result()

                for article in results:
                    url = article["url"]

                    if url in articles:
                        articles[url]["matched_queries"].extend(
                            article["matched_queries"]
                        )

                        articles[url]["score"] = max(
                            articles[url]["score"],
                            article["score"]
                        )
                    else:
                        articles[url] = article

            except Exception:
                errors.append({
                    "category": query["category"],
                    "message": "News search failed."
                })

    ranked_articles = sorted(
        articles.values(),
        key=lambda article: (
            -article["score"],
            article["url"]
        )
    )

    for i, article in enumerate(ranked_articles, start=1):
        article["source_id"] = f"NEWS-{i:03d}"

    if len(errors) == len(queries):
        status = "failed"
    elif errors:
        status = "partial"
    else:
        status = "complete"

    return {
        "status": status,
        "source": "Tavily",
        "queries": queries,
        "search_count": len(queries),
        "article_count": len(ranked_articles),
        "articles": ranked_articles,
        "errors": errors,
        "limitations": [
            "Search results are not exhaustive.",
            "Search relevance does not establish identity.",
            "Ownership-related coverage may concern other properties.",
            "Retrieved excerpts may omit important context.",
            "Raw filings, document downloads and video platforms are excluded; source accessibility is not independently verified."
        ]
    }