
from typing import TypedDict

from talent_scout.schemas.job import JobPosting
from talent_scout.schemas.report import MarketScoutReport
from talent_scout.schemas.search import JobSearchRequest


class ScoutState(TypedDict, total=False):
    request: JobSearchRequest
    jobs: list[JobPosting]
    report: MarketScoutReport
    errors: list[str]
    status: str
