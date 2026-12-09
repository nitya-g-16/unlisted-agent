# Unlisted

Starter repository for an NYC apartment investigation agent.

## Local setup
1. Open this folder in VS Code.
2. Add your Socrata App Token to `.env` as `NYC_APP_TOKEN=...`.
3. Run `uv sync`.
4. Run `uv run python test_api.py` to test NYC Open Data connectivity.
5. Optionally run `uv run uvicorn app:app --reload` and open http://127.0.0.1:8000.

## Project status
Starter scaffold only. Research tools, agent orchestration, evaluation suite and deployment are not implemented. Write DESIGN.md yourself before building. Add the deployed URL, three grader tasks and implemented concept-to-file mappings before submission.
