import json
import logging
from pathlib import Path

from langchain_openai import ChatOpenAI
from langgraph.types import interrupt

from talent_scout.agent.report import generate_market_report
from talent_scout.agent.state import ScoutState
from talent_scout.analysis.batching import (
    create_job_batches,
    validate_batch_coverage,
)
from talent_scout.analysis.market import analyze_market
from talent_scout.analysis.skills import extract_skills_from_jobs
from talent_scout.config.settings import get_settings
from talent_scout.schemas.analysis import MarketNarrative
from talent_scout.schemas.job import JobPosting
from talent_scout.schemas.search import JobSearchRequest
from talent_scout.services.report_exporter import (
    export_report_json,
    export_report_markdown,
)
from talent_scout.tools.job_search_tool import search_jobs

logger = logging.getLogger(__name__)


def prepare_batches_node(state: ScoutState) -> dict:
    """Split all unique jobs into batches of at most 200."""

    jobs = state.get("jobs", [])
    batches = create_job_batches(jobs, batch_size=200)

    return {
        "batches": batches,
        "processed_jobs": [],
        "completed_batch_ids": [],
        "batch_errors": [],
        "status": "batches_prepared",
    }


def analyze_batch_node(state: ScoutState) -> dict:
    """Process one batch. Multiple instances run in parallel."""

    batch_id = state["batch_id"]
    batch_jobs = state.get("batch_jobs", [])

    try:
        processed_jobs = extract_skills_from_jobs(batch_jobs)

        return {
            "processed_jobs": processed_jobs,
            "completed_batch_ids": [batch_id],
        }

    except Exception as exc:
        logger.exception("Batch %s analysis failed", batch_id)

        return {
            "batch_errors": [
                {
                    "batch_id": batch_id,
                    "error": str(exc),
                }
            ],
        }


def aggregate_batches_node(state: ScoutState) -> dict:
    """Validate batch coverage and calculate overall market analysis."""

    original_jobs = state.get("jobs", [])
    processed_jobs = state.get("processed_jobs", [])
    batches = state.get("batches", [])

    expected_batch_ids = list(range(len(batches)))
    completed_batch_ids = state.get("completed_batch_ids", [])
    batch_errors = state.get("batch_errors", [])

    # Every batch must finish exactly once.
    batches_complete = (
        len(completed_batch_ids) == len(expected_batch_ids)
        and sorted(completed_batch_ids) == expected_batch_ids
    )

    # Every original job must be processed exactly once.
    jobs_complete = validate_batch_coverage(
        original_jobs,
        [processed_jobs],
    )

    if batch_errors or not batches_complete or not jobs_complete:
        messages = [f"Batch {item['batch_id']} failed: {item['error']}" for item in batch_errors]

        if not batches_complete:
            messages.append("One or more batches were not completed exactly once.")

        if not jobs_complete:
            messages.append("Job processing coverage validation failed.")

        return {
            "errors": state.get("errors", []) + messages,
            "status": "analysis_failed",
        }

    market_analysis = analyze_market(processed_jobs)

    return {
        "market_analysis": market_analysis,
        "status": "analysis_complete",
    }


def enrich_market_analysis_node(state: ScoutState) -> dict:
    """Use OpenAI to interpret the deterministic market statistics."""

    settings = get_settings()
    analysis = state.get("market_analysis")
    request = state.get("request")

    if analysis is None:
        return {
            "llm_status": "skipped",
            "llm_error": "Market analysis is missing.",
        }

    api_key = getattr(settings, "openai_api_key", "")
    model_name = getattr(settings, "openai_model", "gpt-4.1-mini")

    if not api_key:
        logger.warning("OpenAI API key not configured; skipping LLM enrichment.")
        return {"llm_status": "skipped"}

    try:
        llm = ChatOpenAI(
            model=model_name,
            api_key=api_key,
            temperature=0,
        )

        structured_llm = llm.with_structured_output(MarketNarrative)

        context = {
            "role": request.role if request else "Not specified",
            "location": request.location if request else "Not specified",
            "total_jobs": analysis.total_jobs,
            "unique_companies": analysis.unique_companies,
            "salary_analysis": analysis.salary_analysis.model_dump(),
            "top_skills": [skill.model_dump() for skill in analysis.top_skills[:20]],
        }

        narrative = structured_llm.invoke(
            [
                (
                    "system",
                    (
                        "You are a talent market research analyst. "
                        "Interpret only the supplied statistics. Do not invent "
                        "market facts, trends, salary figures, or causes. "
                        "Clearly distinguish observations from recommendations. "
                        "Return a concise demand summary and useful insights."
                    ),
                ),
                ("human", json.dumps(context, ensure_ascii=False)),
            ]
        )

        enriched_analysis = analysis.model_copy(
            update={
                "demand_summary": narrative.demand_summary,
                "market_insights": narrative.market_insights,
            }
        )

        return {
            "market_analysis": enriched_analysis,
            "llm_status": "completed",
        }

    except Exception as exc:
        logger.exception("OpenAI market interpretation failed")
        return {
            "llm_status": "failed",
            "llm_error": str(exc),
        }


def initialize_node(state: ScoutState) -> dict:
    return {
        "jobs": state.get("jobs", []),
        "errors": state.get("errors", []),
        "status": "initialized",
    }


def clarification_node(state: ScoutState) -> dict:
    role = state.get("role")
    location = state.get("location")

    missing_fields = []
    questions_asked = []
    clarification_answers = {}
    if not role or not role.strip():
        missing_fields.append("role")

    if not location or not location.strip():
        missing_fields.append("location")

    if missing_fields:
        question = (
            "Please provide your target job role and location."
            if len(missing_fields) == 2
            else f"Please provide your target {missing_fields[0]}."
        )
        questions_asked.append(question)
        answer = interrupt(
            {
                "type": "clarification",
                "question": question,
                "missing_fields": missing_fields,
            }
        )

        if not isinstance(answer, dict):
            raise ValueError("Clarification response must be an object.")

        role = answer.get("role", role)
        location = answer.get("location", location)
        clarification_answers = {
            key: str(answer[key]) for key in ("role", "location") if key in answer
        }
    request = JobSearchRequest(
        role=role,
        location=location,
        experience_level=state.get("experience_level"),
        date_posted=state.get("date_posted", "30"),
        results_per_page=state.get("results_per_page", 50),
    )

    return {
        "role": role,
        "location": location,
        "request": request,
        "status": "ready",
        "clarification_question": "",
        "questions_asked": questions_asked,
        "clarification_answers": clarification_answers,
    }


def fetch_jobs_node(state: ScoutState) -> dict:
    """Fetch jobs and accumulate unique postings across search attempts."""
    request = state.get("request")

    if request is None:
        return {
            "jobs": state.get("jobs", []),
            "errors": state.get("errors", []) + ["Job search request is missing."],
            "status": "failed",
        }

    try:
        results = search_jobs.invoke(request.model_dump())

        new_jobs = [JobPosting.model_validate(item) for item in results]

        existing_jobs = state.get("jobs", [])
        combined_jobs = deduplicate_jobs(existing_jobs, new_jobs)

        return {
            "jobs": combined_jobs,
            "search_attempts": state.get("search_attempts", 0) + 1,
            "status": "jobs_fetched",
        }

    except Exception as exc:
        logger.exception("Job retrieval failed")

        return {
            "jobs": state.get("jobs", []),
            "errors": state.get("errors", []) + [str(exc)],
            "status": "failed",
        }


def route_after_fetch(state: ScoutState) -> str:
    """Route failed searches, retries, and successful searches."""

    if state.get("status") == "failed":
        return "complete"

    settings = get_settings()
    jobs = state.get("jobs", [])
    retry_count = state.get("retry_count", 0)

    if len(jobs) < settings.min_job_results and retry_count < settings.max_search_retries:
        return "broaden"

    return "prepare"


def deduplicate_jobs(
    existing_jobs: list[JobPosting],
    new_jobs: list[JobPosting],
) -> list[JobPosting]:
    """Merge job postings while preserving unique job IDs."""
    unique_jobs = {}

    for job in existing_jobs + new_jobs:
        if job.job_id not in unique_jobs:
            unique_jobs[job.job_id] = job

    return list(unique_jobs.values())


def broaden_search_node(state: ScoutState) -> dict:
    """Relax search filters before retrying a low-result search."""
    request = state.get("request")
    retry_count = state.get("retry_count", 0)

    if request is None:
        return {"status": "failed"}

    if retry_count == 0:
        # Retry 1: remove the experience-level restriction.
        updated_request = request.model_copy(update={"experience_level": None})
    elif retry_count == 1:
        # Retry 2: broaden the requested role with a general keyword.
        broader_role = f"{request.role} jobs"
        updated_request = request.model_copy(
            update={"role": broader_role, "experience_level": None}
        )
    else:
        return {"status": "search_complete"}

    return {
        "request": updated_request,
        "retry_count": retry_count + 1,
        "status": "search_broadened",
    }


def route_after_aggregation(state: ScoutState) -> str:
    """Generate a report only when market analysis succeeds."""

    if state.get("status") == "analysis_complete":
        return "generate_report"

    return "complete"


def generate_report_node(state: ScoutState) -> dict:
    """Generate and store the final market scout report."""

    request = state.get("request")
    analysis = state.get("market_analysis")
    jobs = state.get("processed_jobs", state.get("jobs", []))

    if request is None or analysis is None:
        return {
            "errors": state.get("errors", [])
            + ["Cannot generate report: search request or market analysis is missing."],
            "status": "report_failed",
        }

    try:
        report = generate_market_report(
            request=request,
            jobs=jobs,
            analysis=analysis,
            questions_asked=state.get("questions_asked", []),
            clarification_answers=state.get("clarification_answers", {}),
        )

        return {
            "report": report,
            "status": "completed",
        }

    except Exception as exc:
        logger.exception("Report generation failed")

        return {
            "errors": state.get("errors", []) + [f"Report generation failed: {exc}"],
            "status": "report_failed",
        }


def export_report_node(state: ScoutState) -> dict:
    """Export the generated report to JSON and Markdown files."""

    report = state.get("report")

    if report is None:
        return {
            "export_status": "failed",
            "errors": ["Cannot export report: report is missing."],
        }

    try:
        settings = get_settings()
        output_dir = Path(settings.report_output_dir)

        json_path = export_report_json(
            report,
            output_dir / "market_scout_report.json",
        )

        markdown_path = export_report_markdown(
            report,
            output_dir / "market_scout_report.md",
        )

        return {
            "report_json_path": str(json_path),
            "report_markdown_path": str(markdown_path),
            "export_status": "completed",
            "status": "completed",
        }

    except Exception as exc:
        logger.exception("Report export failed")

        return {
            "export_status": "failed",
            "errors": [f"Report export failed: {exc}"],
            "status": "export_failed",
        }
