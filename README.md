# Unlisted — NYC Housing Research Agent

## Project Overview

Unlisted is a multi-agent AI application designed to help prospective renters investigate New York City apartments and apartment buildings before signing a lease. The application brings together information from NYC Open Data and external public sources, allowing users to research housing conditions, building violations, pest history, neighborhood complaints, ownership, and litigation.

Users can enter a property address for a comprehensive investigation or ask a specific question about a property. Unlisted determines which research areas are relevant, retrieves and analyzes the corresponding data, and presents its findings through an interactive dashboard and an evidence-backed investigation report.

The application specializes in apartment research and uses NYC PLUTO property classifications to exclude unsupported property types, including single-family and two-family homes.

## Deployed Application

**Live application:** [Unlisted](https://unlisted-208281681657.us-east1.run.app)

The application is deployed on Google Cloud Run with continuous deployment from GitHub. Sign in using your Columbia account to access the application.

## Tasks for Graders

### Task 1: Comprehensive Property Investigation

**Steps:**

1. Open the deployed application.
2. Enter the following query:

   > Tell me everything about 72 W 108th St, Manhattan, 10025.

3. Click **Investigate** and wait for the research to complete.
4. Explore the Overview, Housing, Neighborhood, Ownership, and News tabs.

**Expected results:**

- Property characteristics and building registration information.
- Historical and open housing violations categorized by severity.
- Housing complaints, bedbug history, and building violations.
- Neighborhood-level 311 service requests and noise statistics.
- Registered ownership, management contacts, and housing litigation records.
- Relevant external news and public records, with distinctions between property-specific and ownership-related findings.
- A generated investigation report, automated critic review, and links to original evidence sources.

During testing, this property had 264 historical HPD violations, including 18 open violations. The agent also identified a $514,000 settlement involving the property's registered head officer and associated management company.

### Task 2: Apartment-Specific Pest Investigation

**Steps:**

1. Start a new investigation.
2. Enter the following query:

   > Does apartment 2C at 72 W 108th St, Manhattan, 10025 have any pest problems?

3. Click **Investigate**.

**Expected results:**

- The router selects housing research rather than launching a comprehensive investigation.
- The dashboard and report prioritize findings relevant to apartment 2C.
- HPD records identify Class C violations for mice and roaches.
- The agent distinguishes apartment-specific violations from building-wide pest and bedbug records.
- Building-wide information is clearly labeled to avoid attributing conditions in other apartments to the requested unit.

### Task 3: Neighborhood Noise Investigation

**Steps:**

1. Start a new investigation.
2. Enter the following query:

   > How noisy is the neighborhood around 72 W 108th St, Manhattan, 10025?

3. Click **Investigate**.

**Expected results:**

- The router selects neighborhood research.
- The agent retrieves neighborhood-level 311 service requests within a 250-meter radius over the previous 365 days.
- The dashboard displays complaint categories, noise-related requests, nighttime submissions, and historical trends.
- The report explains that 311 complaints represent reported concerns rather than independently verified incidents.

**Note:** All investigations retrieve live public data. Exact counts, news findings, and response times may vary. If an external data source is unavailable, the application returns available findings and communicates its limitations.

## Agent Architecture

Unlisted uses a multi-agent architecture consisting of the following components:

- **Router:** Interprets the user's question and creates a structured research plan.
- **Property Resolution:** Validates the address, retrieves building identifiers, and checks whether the property falls within the supported apartment research scope.
- **Specialized Researchers:** Retrieve housing, neighborhood, ownership, and litigation records using external tools.
- **News Researcher:** Searches external sources for relevant property, ownership, and management findings. Findings are validated against the property address or registered entities to reduce unrelated results.
- **Generator:** Synthesizes retrieved evidence into an investigation report.
- **Critic:** Reviews the generated report for factual inconsistencies, unsupported claims, and incorrect interpretations, requesting revisions when necessary.

Independent researchers execute in parallel. Numerical statistics are calculated using deterministic Python functions rather than relying on the language model for calculations.

The generator/critic revision process is limited to three revision cycles. If the report cannot be approved within the revision or execution limits, the application returns available evidence with a review limitation rather than continuing indefinitely.

## Course Concepts

| Concept | Concept Group | Implementation |
| --- | --- | --- |
| Structured Output | Tools and Harnesses | `agents/router.py`, `agents/news_researcher.py`, `agents/critic.py` |
| Guardrails | Tools and Harnesses | `agents/router.py`, `tools/geocode.py`, `tools/property.py`, `agents/news_researcher.py`, `agents/budget.py`, `agents/pipeline.py` |
| Router Pattern | Multi-Agent | `agents/router.py` |
| Parallel Fan-Out | Multi-Agent | `agents/orchestrator.py`, `agents/researcher.py` |
| Generator/Critic Pattern | Multi-Agent | `agents/generator.py`, `agents/critic.py`, `agents/pipeline.py` |
| Generating Charts | Text2SQL | `tools/analytics.py`, `static/script.js` |

### Additional Guardrail Demonstrations

**Unsupported Request**

Enter:

> Is 72 W 108th St available to rent?

The agent identifies the request as outside its supported research scope and returns a limitation message without launching an investigation.

**Unsupported Property Type**

Enter:

> 105-02 Martense Ave, Queens.

The application identifies the property as an unsupported residential property type using NYC PLUTO classifications and returns an outside-research-scope message before launching the full investigation.

These guardrails prevent unnecessary external API calls and reduce latency and token consumption.

## Data Sources

- NYC HPD Housing Maintenance Code Violations
- NYC HPD Housing Complaints and Problems
- NYC HPD Bedbug Reporting
- NYC DOB Violations
- NYC 311 Service Requests
- NYC PLUTO Property Data
- NYC HPD Housing Litigation
- NYC HPD Property Registration and Registration Contacts
- NYC GeoSearch and Geoclient
- External news and public records through Tavily
- Google Street View

## Technologies

- Python
- FastAPI
- Gemini
- LiteLLM
- Pydantic
- NYC Open Data APIs
- Tavily Search API
- Google Maps API
- HTML, CSS, and JavaScript
- Docker
- Google Cloud Run
- Google Cloud Build
- Google Secret Manager

## Repository Structure

| File or Directory | Description |
| --- | --- |
| `agents/` | Agent implementations, orchestration, report generation, and evidence review. |
| `tools/` | External API integrations, property resolution, and data processing. |
| `static/` | Frontend interface and interactive dashboard. |
| `tests/` | Automated regression tests. |
| `app.py` | FastAPI application. |
| `Dockerfile` | Container configuration for Cloud Run. |
| `DESIGN.md` | Project design document. |
| `submission.json` | Deployment URL and author information. |

## Limitations

Unlisted relies on the availability, completeness, and accuracy of public records. Historical violations do not necessarily establish current building conditions, complaints do not establish verified incidents, and ownership-related findings do not necessarily apply directly to the investigated property.

Bedbug filings are owner-reported, and apartment-specific records may be incomplete. News validation may exclude relevant coverage when a connection to the property or registered entities cannot be established.

Automated evidence review does not guarantee factual accuracy. Users are encouraged to review original sources and independently verify property conditions before signing a lease.
