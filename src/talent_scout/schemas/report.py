from typing import Literal

from pydantic import BaseModel, Field

from talent_scout.schemas.analysis import MarketAnalysis
from talent_scout.schemas.job import JobPosting
from talent_scout.schemas.search import JobSearchRequest


class EvidenceInsight(BaseModel):
    finding: str
    confidence: Literal["High", "Medium", "Low"]
    evidence_count: int = Field(ge=0)
    rationale: str


class HiringRecommendations(BaseModel):
    suggested_title: str
    salary_band: str
    top_skills_for_job_description: list[str] = Field(default_factory=list)


class HiringOutlook(BaseModel):
    classification: Literal["Favourable", "Competitive", "Hard to fill"]
    reason: str


class RunNotes(BaseModel):
    questions_asked: list[str] = Field(default_factory=list)
    clarification_answers: dict[str, str] = Field(default_factory=dict)
    postings_analysed: int = 0
    assumptions: list[str] = Field(default_factory=list)


class MarketScoutReport(BaseModel):
    search_request: JobSearchRequest
    analysis: MarketAnalysis
    jobs: list[JobPosting] = Field(default_factory=list)
    generated_at: str
    summary: str = ""
    insights: list[EvidenceInsight] = Field(default_factory=list)
    recommendations: HiringRecommendations | None = None
    hiring_outlook: HiringOutlook | None = None
    run_notes: RunNotes = Field(default_factory=RunNotes)
