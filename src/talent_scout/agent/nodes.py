
import logging

from langgraph.types import interrupt

from talent_scout.agent.state import ScoutState
from talent_scout.schemas.job import JobPosting
from talent_scout.schemas.search import JobSearchRequest
from talent_scout.tools.job_search_tool import search_jobs
from talent_scout.config.settings import get_settings

logger = logging.getLogger(__name__)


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
    }

def fetch_jobs_node(state: ScoutState) -> dict:
    """Fetch jobs and accumulate unique postings across search attempts."""
    request = state.get("request")

    if request is None:
        return {
            "jobs": state.get("jobs", []),
            "errors": state.get("errors", []) + [
                "Job search request is missing."
            ],
            "status": "failed",
        }

    try:
        results = search_jobs.invoke(request.model_dump())

        new_jobs = [
            JobPosting.model_validate(item)
            for item in results
        ]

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
    settings = get_settings()
    jobs = state.get("jobs", [])
    retry_count = state.get("retry_count", 0)

    if (
        len(jobs) < settings.min_job_results
        and retry_count < settings.max_search_retries
        and state.get("status") != "failed"
    ):
        return "broaden"

    return "complete"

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
        updated_request = request.model_copy(
            update={"experience_level": None}
        )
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