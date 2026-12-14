from talent_scout.analysis.market import analyze_market
from talent_scout.schemas.analysis import MarketAnalysis
from talent_scout.schemas.job import JobPosting


def make_job(
    job_id: str,
    company: str | None = "Acme",
    description: str | None = "Python and SQL required",
    salary_min: float | None = 50000,
    salary_max: float | None = 70000,
) -> JobPosting:
    return JobPosting(
        job_id=job_id,
        title="Python Developer",
        company=company,
        description=description,
        salary_min=salary_min,
        salary_max=salary_max,
        currency="INR",
    )


def test_returns_market_analysis_model():
    result = analyze_market([make_job("1")])

    assert isinstance(result, MarketAnalysis)


def test_empty_jobs():
    result = analyze_market([])

    assert result.total_jobs == 0
    assert result.unique_companies == 0
    assert result.top_skills == []
    assert result.salary_analysis.records_with_salary == 0
    assert "No recognized skills" in result.demand_summary


def test_counts_unique_companies_case_insensitively():
    jobs = [
        make_job("1", company="Google"),
        make_job("2", company="google"),
        make_job("3", company="Microsoft"),
        make_job("4", company=None),
        make_job("5", company=" "),
    ]

    result = analyze_market(jobs)

    assert result.total_jobs == 5
    assert result.unique_companies == 2


def test_integrates_salary_analysis():
    jobs = [
        make_job("1", salary_min=50000, salary_max=70000),
        make_job("2", salary_min=60000, salary_max=80000),
    ]

    result = analyze_market(jobs)

    assert result.salary_analysis.records_with_salary == 2
    assert result.salary_analysis.minimum == 50000
    assert result.salary_analysis.maximum == 80000


def test_integrates_skill_demand():
    jobs = [
        make_job("1", description="Python SQL"),
        make_job("2", description="Python Django"),
        make_job("3", description="Python"),
    ]

    result = analyze_market(jobs)

    assert result.top_skills[0].skill == "python"
    assert result.top_skills[0].count == 3


def test_generates_demand_summary():
    result = analyze_market(
        [
            make_job("1", description="Python developer"),
            make_job("2", description="Python engineer"),
        ]
    )

    assert "python" in result.demand_summary.lower()
    assert "2 of 2" in result.demand_summary


def test_handles_unrecognized_skills():
    result = analyze_market(
        [
            JobPosting(
                job_id="1",
                title="General Associate",
                company="Acme",
                description="A role requiring excellent communication",
            ),
        ]
    )

    assert result.top_skills == []
    assert "No recognized skills" in result.demand_summary


def test_respects_top_skills_limit():
    result = analyze_market(
        [make_job("1", description="Python Java SQL React")],
        top_skills=2,
    )

    assert len(result.top_skills) == 2


def test_generates_market_insights():
    result = analyze_market([make_job("1")])

    assert len(result.market_insights) >= 3
    assert any("unique companies" in item for item in result.market_insights)
