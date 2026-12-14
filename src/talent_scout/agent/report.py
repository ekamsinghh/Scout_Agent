
from datetime import datetime, timezone

from talent_scout.analysis.market import analyze_market
from talent_scout.schemas.report import MarketScoutReport
from talent_scout.schemas.search import JobSearchRequest
from talent_scout.schemas.job import JobPosting


def generate_market_report(
    request: JobSearchRequest,
    jobs: list[JobPosting],
) -> MarketScoutReport:
    """Generate a validated market research report."""

    analysis = analyze_market(jobs)

    return MarketScoutReport(
        search_request=request,
        analysis=analysis,
        jobs=jobs,
        generated_at=datetime.now(timezone.utc).isoformat(),
    )
