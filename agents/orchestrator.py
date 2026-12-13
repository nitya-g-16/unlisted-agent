import time
from contextvars import copy_context

from concurrent.futures import (
    ThreadPoolExecutor,
    wait, FIRST_COMPLETED
)

from agents.router import create_research_plan
from agents.researcher import run_researcher
from agents.news_integration import run_news_investigation

from tools.property import (
    resolve_property,
    AddressClarificationError, UnsupportedPropertyError
)


def run_investigation(question: str, on_event=None, deadline=None):
    deadline = deadline or time.monotonic() + 170

    start_time = time.perf_counter()
    activity = []

    def log(stage, message):

        event = {
            "stage": stage,
            "message": message,
            "elapsed_seconds": round(
                time.perf_counter() - start_time,
                2
            )
        }

        activity.append(event)

        if on_event is not None:
            on_event(event)

        print(f"[{stage}] {message}")

    # 1. Create research plan

    log("router", "Creating research plan")

    plan = create_research_plan(question)

    if plan.scope == "outside_nyc":
        log("router", "Address outside NYC coverage")
        return {
            "status": "outside_nyc",
            "question": ("This address is outside New York City. Unlisted only supports "
                         "properties in Manhattan, Brooklyn, Queens, the Bronx, and Staten Island. "
                         "Please enter an NYC property address."),
            "plan": plan.model_dump(),
            "activity": activity
        }

    if plan.scope == "unsupported":
        log("router", "Request outside supported research scope")
        return {
            "status": "unsupported",
            "question": (
                "Unlisted cannot provide active rental listings, current asking rents, "
                "real-time apartment availability, or unrelated services. "
                "For listings or availability, check a rental platform or contact management. "
                "Unlisted can investigate NYC housing conditions, violations, "
                "ownership history, and neighborhood complaints."
            ),
            "plan": plan.model_dump(),
            "activity": activity
        }

    if plan.clarification_needed:

        return {
            "status": "clarification_required",
            "question": plan.clarification_question,
            "plan": plan.model_dump(),
            "activity": activity
        }

    include_news = plan.include_news

    areas = [
        area for area in plan.research_areas
        if area != "news"
    ]

    if include_news and "ownership" not in areas:
        areas.append("ownership")

    log(
        "router",
        f"Selected research areas: {areas}"
    )

    if include_news:
        log(
            "router",
            "External news research selected"
        )

    # 2. Resolve property

    log("property", "Resolving property address")

    try:

        context = resolve_property(
            plan.address,
            plan.apartment
        )

    except UnsupportedPropertyError as error:
        return {"status": "unsupported", "question": str(error), "activity": activity}

    except AddressClarificationError as error:

        return {
            "status": "clarification_required",
            "question": str(error),
            "candidates": error.candidates,
            "activity": activity
        }

    except ValueError as error:

        return {
            "status": "clarification_required",
            "question": str(error),
            "activity": activity
        }

    log(
        "property",
        f"Resolved {context.address}, {context.borough}"
    )

    # 3. Parallel research

    results = {}

    log(
        "research",
        f"Launching {len(areas)} researchers"
    )

    def failed(area, reason):
        return {"research_area": area, "status": "failed", "summary": reason,
                "evidence": {}, "activity": [], "errors": [{"error": reason}]}

    executor = ThreadPoolExecutor(max_workers=max(1, len(areas) + int(include_news)))
    pending = {executor.submit(run_researcher, area=area, question=question,
                              context=context, plan=plan): area for area in areas}
    try:
        while pending:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                break
            done, _ = wait(pending, timeout=remaining, return_when=FIRST_COMPLETED)
            if not done:
                break
            for future in done:
                area = pending.pop(future)
                try:
                    results[area] = future.result()
                except Exception:
                    results[area] = failed(area, "Research source failed.")
                log("research", f"{area} finished: {results[area]['status']}")
                if include_news and area == "ownership" and time.monotonic() < deadline:
                    log("news", "Searching external news and public records")
                    pending[executor.submit(copy_context().run, run_news_investigation, context, results[area])] = "news"
        for area in areas + (["news"] if include_news else []):
            if area not in results:
                results[area] = failed(area, "Research time budget exhausted; source not included.")
                log("research", f"{area} omitted: time budget exhausted")
    finally:
        executor.shutdown(wait=False, cancel_futures=True)

    # 5. Aggregate results

    ordered_results = [
        results[area]
        for area in areas
    ]

    if include_news:
        ordered_results.append(results["news"])

    if all(
        result["status"] == "complete"
        for result in ordered_results
    ):
        status = "complete"

    elif any(
        result["status"] != "failed"
        and result["evidence"]
        for result in ordered_results
    ):
        status = "partial"

    else:
        status = "failed"

    total_tools = sum(
        len(result["evidence"])
        for result in ordered_results
    )

    log(
        "orchestrator",
        f"Research finished with status: {status}"
    )

    return {
        "status": status,
        "original_question": question,
        "plan": plan.model_dump(),
        "property": context.model_dump(exclude={"pluto_evidence"}),
        "research_results": ordered_results,
        "total_tools_used": total_tools,
        "elapsed_seconds": round(
            time.perf_counter() - start_time,
            2
        ),
        "activity": activity
    }