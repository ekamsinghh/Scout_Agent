from datetime import UTC, datetime

from talent_scout.analysis.market import analyze_market
from talent_scout.schemas.analysis import MarketAnalysis
from talent_scout.schemas.job import JobPosting
from talent_scout.schemas.report import MarketScoutReport
from talent_scout.schemas.search import JobSearchRequest


def generate_market_report(
    request: JobSearchRequest,
    jobs: list[JobPosting],
    analysis: MarketAnalysis | None = None,
) -> MarketScoutReport:
    """Generate a validated market research report."""

    final_analysis = analysis or analyze_market(jobs)

    return MarketScoutReport(
        search_request=request,
        analysis=final_analysis,
        jobs=jobs,
        generated_at=datetime.now(UTC).isoformat(),
    )
