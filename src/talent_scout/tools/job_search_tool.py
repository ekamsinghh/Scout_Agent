
from langchain.tools import tool

from talent_scout.schemas.search import JobSearchRequest
from talent_scout.services.adzuna_client import AdzunaClient


@tool
def search_jobs(
    role: str,
    location: str,
    experience_level: str | None = None,
    date_posted: str = "30",
    results_per_page: int = 50,
) -> list[dict]:
    """Search Adzuna for job postings matching a role and location."""

    request = JobSearchRequest(
        role=role,
        location=location,
        experience_level=experience_level,
        date_posted=date_posted,
        results_per_page=results_per_page,
    )

    client = AdzunaClient()
    jobs = client.search_jobs(request)

    return [job.model_dump() for job in jobs]
