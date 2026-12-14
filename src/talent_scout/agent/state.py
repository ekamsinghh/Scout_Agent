import operator
from typing import Annotated, TypedDict

from talent_scout.schemas.analysis import MarketAnalysis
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
    market_analysis: MarketAnalysis

    errors: list[str]
    status: str
    clarification_question: str
    retry_count: int
    search_attempts: int

    # Batch preparation and worker input.
    batches: list[list[JobPosting]]
    batch_id: int
    batch_jobs: list[JobPosting]

    # Parallel workers append to these fields.
    processed_jobs: Annotated[list[JobPosting], operator.add]
    completed_batch_ids: Annotated[list[int], operator.add]
    batch_errors: Annotated[list[dict], operator.add]

    report_json_path: str
    report_markdown_path: str
    export_status: str

    llm_status: str
    llm_error: str

    questions_asked: list[str]
    clarification_answers: dict[str, str]
