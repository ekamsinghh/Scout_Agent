
from datetime import datetime

from talent_scout.agent.report import generate_market_report
from talent_scout.schemas.report import MarketScoutReport
from talent_scout.schemas.search import JobSearchRequest
from talent_scout.schemas.job import JobPosting


def make_request():
    return JobSearchRequest(
        role="Python Developer",
        location="Bengaluru",
    )


def make_jobs():
    return [
        JobPosting(
            job_id="1",
            title="Python Developer",
            company="Google",
            location="Bengaluru",
            description="Python, Django and SQL",
            salary_min=50000,
            salary_max=80000,
            currency="INR",
        ),
        JobPosting(
            job_id="2",
            title="Backend Developer",
            company="Microsoft",
            location="Bengaluru",
            description="Python and SQL",
            salary_min=60000,
            salary_max=90000,
            currency="INR",
        ),
    ]


def test_generates_valid_report():
    report = generate_market_report(make_request(), make_jobs())

    assert isinstance(report, MarketScoutReport)


def test_report_contains_search_request():
    request = make_request()

    report = generate_market_report(request, make_jobs())

    assert report.search_request == request
    assert report.search_request.role == "Python Developer"
    assert report.search_request.location == "Bengaluru"


def test_report_contains_market_analysis():
    report = generate_market_report(make_request(), make_jobs())

    assert report.analysis.total_jobs == 2
    assert report.analysis.unique_companies == 2
    assert report.analysis.salary_analysis.records_with_salary == 2
    assert report.analysis.top_skills


def test_report_contains_original_jobs():
    jobs = make_jobs()

    report = generate_market_report(make_request(), jobs)

    assert len(report.jobs) == 2
    assert report.jobs[0].job_id == "1"


def test_report_has_valid_generation_timestamp():
    report = generate_market_report(make_request(), make_jobs())

    generated_at = datetime.fromisoformat(report.generated_at)

    assert generated_at.tzinfo is not None


def test_report_handles_empty_jobs():
    report = generate_market_report(make_request(), [])

    assert report.analysis.total_jobs == 0
    assert report.jobs == []
    assert report.analysis.top_skills == []
