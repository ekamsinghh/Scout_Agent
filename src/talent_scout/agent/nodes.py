
from langgraph.types import interrupt

from talent_scout.agent.state import ScoutState
from talent_scout.schemas.search import JobSearchRequest


def initialize_node(state: ScoutState) -> dict:
    return {
        "jobs": state.get("jobs", []),
        "errors": state.get("errors", []),
        "status": "initialized",
    }


def clarification_node(state: ScoutState) -> dict:
    """Ask for missing search details and resume with the user's answer."""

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
