
from pydantic import BaseModel, Field

from talent_scout.schemas.analysis import MarketAnalysis
from talent_scout.schemas.job import JobPosting
from talent_scout.schemas.search import JobSearchRequest


class MarketScoutReport(BaseModel):
    search_request: JobSearchRequest
    analysis: MarketAnalysis
    jobs: list[JobPosting] = Field(default_factory=list)
    generated_at: str
