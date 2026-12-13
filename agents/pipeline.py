import time

from agents.budget import bounded_call
from agents.orchestrator import run_investigation
from agents.generator import generate_report
from agents.critic import review_report


def run_pipeline(question, max_revisions=3, on_event=None):

    max_revisions = max(0, min(3, int(max_revisions)))
    start_time = time.perf_counter()

    deadline = time.monotonic() + 230
    research_deadline = deadline - 60
    try:
        investigation = bounded_call(research_deadline + 1, run_investigation,
            question, on_event=on_event, deadline=research_deadline)
    except TimeoutError:
        return {"status": "failed", "question": "Research timed out before a result was available. Try a narrower question."}

    if investigation["status"] in [
        "clarification_required",
        "unsupported",
        "outside_nyc",
        "failed"
    ]:
        return investigation

    reviews = []

    def log(stage, message):

        event = {
            "stage": stage,
            "message": message,
            "elapsed_seconds": round(
                time.perf_counter() - start_time, 2
            )
        }

        investigation["activity"].append(event)

        if on_event is not None:
            on_event(event)

        print(f"[{stage}] {message}")

    # Generate initial report

    log("generator", "Generating investigation report")

    try:
        report = bounded_call(min(deadline - 15, time.monotonic() + 35), generate_report, investigation)
    except Exception:
        report = "Research evidence is available in the dashboard. A narrative report could not be generated within the available time. Review the retrieved records and source limitations."
        investigation["status"] = "partial"
        max_revisions = -1

    approved = False
    revisions = 0

    # Review and revise

    for attempt in range(max_revisions + 1):

        log(
            "critic",
            f"Reviewing report, attempt {attempt + 1}"
        )

        try:

            review = bounded_call(min(deadline, time.monotonic() + 30), review_report,
                report,
                investigation
            )

        except Exception as error:

            log("critic", "Report review failed")

            investigation["review_error"] = type(error).__name__

            break

        reviews.append(review.model_dump())

        log(
            "critic",
            f"Identified {len(review.issues)} issues"
        )

        if review.approved:

            approved = True

            log("critic", "Report approved")

            break

        if attempt == max_revisions:

            log("critic", "Revision limit reached")

            break

        log(
            "generator",
            f"Revising report, revision {attempt + 1}"
        )

        try:

            report = bounded_call(min(deadline - 10, time.monotonic() + 30), generate_report,
                investigation,
                previous_report=report,
                feedback=review.model_dump()
            )

            revisions += 1

        except Exception as error:

            log("generator", "Report revision failed")

            investigation["revision_error"] = type(error).__name__

            break

    # Return final result

    if not approved:
        report = ("The automated review did not approve a narrative report within the available revision or time budget. "
                  "The dashboard contains retrieved evidence and source limitations; review the original records before relying on them.")
    investigation["report"] = report

    investigation["critic_reviews"] = reviews

    investigation["critic_approved"] = approved

    investigation["revision_count"] = revisions

    investigation["report_status"] = (
        "approved" if approved
        else "unverified"
    )

    if not approved:

        investigation["report_warning"] = (
            "This report did not pass the automated "
            "evidence review. Some findings may require "
            "additional verification."
        )

    investigation["total_elapsed_seconds"] = round(
        time.perf_counter() - start_time,
        2
    )

    log("pipeline", "Investigation finished")

    return investigation