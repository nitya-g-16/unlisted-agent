from collections import Counter
from datetime import datetime


def normalize(value):
    return str(value or "").strip().upper()


def count_categories(records, field):
    return dict(
        Counter(
            record.get(field) or "Unknown"
            for record in records
        ).most_common()
    )


def monthly_counts(records, date_field):
    counts = Counter()

    for record in records:
        date = record.get(date_field)

        if date and len(date) >= 7:
            counts[date[:7]] += 1

    return dict(sorted(counts.items()))


def deduplicate(records, id_field):
    seen = set()
    unique = []

    for record in records:
        identifier = record.get(id_field)

        if identifier is not None:
            if identifier in seen:
                continue

            seen.add(identifier)

        unique.append(record)

    return unique


def source_metadata(result):
    return {
        "dataset_id": result["dataset_id"],
        "source_url": result["source_url"],
        "records_retrieved": result["record_count"],
        "truncated": result["truncated"]
    }


def summarize_hpd_violations(result, apartment=None):

    records = deduplicate(
        result["records"], "violationid"
    )

    open_records = [
        r for r in records
        if normalize(r.get("violationstatus")) == "OPEN"
    ]

    closed_records = [
        r for r in records
        if normalize(r.get("violationstatus"))
        in {"CLOSE", "CLOSED"}
    ]

    summary = {
        "source": source_metadata(result),
        "total_violations": len(records),
        "open_violations": len(open_records),
        "closed_violations": len(closed_records),
        "unknown_status": (
            len(records)
            - len(open_records)
            - len(closed_records)
        ),
        "all_by_class": count_categories(records, "class"),
        "open_by_class": count_categories(
            open_records, "class"
        ),
        "monthly_inspections": monthly_counts(
            records, "inspectiondate"
        ),
        "recent_open_violations": [
            {
                "violation_id": r.get("violationid"),
                "apartment": r.get("apartment"),
                "class": r.get("class"),
                "inspection_date": r.get("inspectiondate"),
                "description": r.get("novdescription"),
                "current_status": r.get("currentstatus")
            }
            for r in open_records[:20]
        ]
    }

    if apartment:
        apartment_records = [
            r for r in records
            if normalize(r.get("apartment"))
            == normalize(apartment)
        ]

        summary["apartment_findings"] = {
            "apartment": apartment,
            "total_violations": len(apartment_records),
            "open_violations": sum(
                normalize(r.get("violationstatus")) == "OPEN"
                for r in apartment_records
            ),
            "records": apartment_records
        }

    return summary


def summarize_hpd_complaints(result):

    records = deduplicate(
        result["records"], "problem_id"
    )

    complaint_ids = {
        r["complaint_id"]
        for r in records
        if r.get("complaint_id")
    }

    return {
        "source": source_metadata(result),
        "total_reported_problems": len(records),
        "unique_complaints": len(complaint_ids),
        "problem_categories": count_categories(
            records, "major_category"
        ),
        "problem_locations": count_categories(
            records, "unit_type"
        ),
        "problem_statuses": count_categories(
            records, "problem_status"
        ),
        "inspection_outcomes": count_categories(
            records, "status_description"
        ),
        "monthly_reported_problems": monthly_counts(
            records, "received_date"
        ),
        "recent_problems": [
            {
                "complaint_id": r.get("complaint_id"),
                "problem_id": r.get("problem_id"),
                "received_date": r.get("received_date"),
                "apartment": r.get("apartment"),
                "unit_type": r.get("unit_type"),
                "category": r.get("major_category"),
                "subcategory": r.get("minor_category"),
                "outcome": r.get("status_description"),
                "311_key": r.get("unique_key")
            }
            for r in records[:20]
        ]
    }


def summarize_311(result):

    records = deduplicate(
        result["records"], "unique_key"
    )

    noise_records = [
        r for r in records
        if normalize(
            r.get("complaint_type")
        ).startswith("NOISE")
    ]

    nighttime_noise = []

    for record in noise_records:

        try:
            hour = datetime.fromisoformat(
                record["created_date"]
            ).hour

            if hour >= 22 or hour < 6:
                nighttime_noise.append(record)

        except (KeyError, ValueError, TypeError):
            continue

    return {
        "source": source_metadata(result),
        "total_requests": len(records),
        "categories": count_categories(
            records, "complaint_type"
        ),
        "statuses": count_categories(records, "status"),
        "monthly_requests": monthly_counts(
            records, "created_date"
        ),
        "noise_requests": len(noise_records),
        "noise_percentage": round(
            100 * len(noise_records) / len(records), 2
        ) if records else None,
        "nighttime_noise_requests": len(nighttime_noise),
        "recent_requests": [
            {
                "request_id": r.get("unique_key"),
                "date": r.get("created_date"),
                "category": r.get("complaint_type"),
                "description": r.get("descriptor"),
                "address": r.get("incident_address"),
                "status": r.get("status"),
                "resolution": r.get(
                    "resolution_description"
                )
            }
            for r in records[:20]
        ]
    }


def summarize_bedbugs(result):

    records = sorted(
        result["records"],
        key=lambda r: r.get("filing_date", ""),
        reverse=True
    )

    periods = {}

    for record in records:

        period = (
            record.get("filing_period_start_date"),
            record.get("filling_period_end_date")
        )

        if period == (None, None):
            continue

        if period not in periods:
            periods[period] = record

    history = []

    for period, record in periods.items():

        history.append({
            "period_start": period[0],
            "period_end": period[1],
            "filing_date": record.get("filing_date"),
            "total_units": record.get("of_dwelling_units"),
            "infested_units": record.get(
                "infested_dwelling_unit_count"
            ),
            "eradicated_units": record.get(
                "eradicated_unit_count"
            ),
            "reinfested_units": record.get(
                "re_infested_dwelling_unit"
            )
        })

    return {
        "source": source_metadata(result),
        "total_filings": len(records),
        "unique_reporting_periods": len(history),
        "latest_filing": history[0] if history else None,
        "history": history,
        "reporting_type": "Owner-reported"
    }


def summarize_dob(result):

    records = deduplicate(result["records"], "number")

    return {
        "source": source_metadata(result),
        "total_violations": len(records),
        "categories": count_categories(
            records, "violation_category"
        ),
        "violations": [
            {
                "violation_id": r.get("number"),
                "category": r.get("violation_category"),
                "issue_date": r.get("issue_date"),
                "description": r.get("description"),
                "disposition_date": r.get("disposition_date"),
                "disposition_comments": r.get(
                    "disposition_comments"
                )
            }
            for r in records[:30]
        ]
    }


def summarize_litigation(result):

    records = deduplicate(
        result["records"], "litigationid"
    )

    return {
        "source": source_metadata(result),
        "total_cases": len(records),
        "case_types": count_categories(records, "casetype"),
        "case_statuses": count_categories(
            records, "casestatus"
        ),
        "cases": [
            {
                "litigation_id": r.get("litigationid"),
                "case_type": r.get("casetype"),
                "opened": r.get("caseopendate"),
                "status": r.get("casestatus"),
                "judgment": r.get("casejudgement"),
                "harassment_finding": r.get(
                    "findingofharassment"
                ),
                "respondent": r.get("respondent")
            }
            for r in records[:30]
        ]
    }


def match_311_hpd(property_311, hpd_complaints):

    requests = {
        str(r["unique_key"]): r
        for r in property_311["records"]
        if r.get("unique_key")
    }

    matches = {}

    for problem in hpd_complaints["records"]:

        key = str(problem.get("unique_key") or "")

        if key in requests:

            if key not in matches:
                matches[key] = {
                    "311_request_id": key,
                    "311_category": requests[key].get(
                        "complaint_type"
                    ),
                    "hpd_problems": []
                }

            matches[key]["hpd_problems"].append({
                "complaint_id": problem.get("complaint_id"),
                "problem_id": problem.get("problem_id"),
                "category": problem.get("major_category"),
                "outcome": problem.get("status_description")
            })

    return {
        "matched_311_requests": len(matches),
        "matches": list(matches.values())
    }