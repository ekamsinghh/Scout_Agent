
import logging

from langgraph.types import interrupt

from talent_scout.agent.state import ScoutState
from talent_scout.schemas.job import JobPosting
from talent_scout.schemas.search import JobSearchRequest
from talent_scout.tools.job_search_tool import search_jobs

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
    """Fetch and normalize job postings using the Adzuna search tool."""

    request = state.get("request")

    if request is None:
        return {
            "jobs": [],
            "errors": ["Job search request is missing."],
            "status": "failed",
        }

    try:
        results = search_jobs.invoke(request.model_dump())
        jobs = [JobPosting.model_validate(item) for item in results]

        return {
            "jobs": jobs,
            "status": "jobs_fetched",
        }

    except Exception as exc:
        logger.exception("Job retrieval failed")

        return {
            "jobs": [],
            "errors": state.get("errors", []) + [str(exc)],
            "status": "failed",
        }
