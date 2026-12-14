
from typing import TypedDict

from talent_scout.schemas.job import JobPosting
from talent_scout.schemas.report import MarketScoutReport
from talent_scout.schemas.search import JobSearchRequest


class ScoutState(TypedDict, total=False):
    role: str
    location: str
    experience_level: str | None
    date_posted: str
    results_per_page: int

    request: JobSearchRequest
    jobs: list[JobPosting]
    report: MarketScoutReport
    errors: list[str]
    status: str
    clarification_question: str
    retry_count: int
    search_attempts: int
