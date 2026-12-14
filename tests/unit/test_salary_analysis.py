import pytest

from talent_scout.analysis.salary import (
    analyze_salary,
    normalize_annual_salary,
)
from talent_scout.schemas.job import JobPosting


def make_job(
    job_id: str,
    salary_min: float | None = None,
    salary_max: float | None = None,
    currency: str | None = "INR",
    salary_period: str = "annual",
) -> JobPosting:
    return JobPosting(
        job_id=job_id,
        title="Python Developer",
        salary_min=salary_min,
        salary_max=salary_max,
        currency=currency,
        salary_period=salary_period,
    )


def test_normalize_annual_salary():
    assert normalize_annual_salary(100000, "annual") == 100000
    assert normalize_annual_salary(10000, "monthly") == 120000
    assert normalize_annual_salary(100, "hourly") == 208000


def test_normalize_unsupported_period():
    with pytest.raises(ValueError):
        normalize_annual_salary(1000, "fortnightly")


def test_salary_statistics():
    jobs = [
        make_job("1", 500000, 700000),
        make_job("2", 600000, 800000),
        make_job("3", 400000, 600000),
    ]

    result = analyze_salary(jobs)

    assert result.sample_size == 3
    assert result.records_with_salary == 3
    assert result.minimum == 400000
    assert result.maximum == 800000
    assert result.average == pytest.approx(600000)
    assert result.median == 600000
    assert result.currency == "INR"


def test_missing_salary_values():
    jobs = [
        make_job("1", 500000, 700000),
        make_job("2"),
    ]

    result = analyze_salary(jobs)

    assert result.sample_size == 2
    assert result.records_with_salary == 1
    assert result.average == 600000


def test_empty_jobs():
    result = analyze_salary([])

    assert result.sample_size == 0
    assert result.records_with_salary == 0
    assert result.average is None


def test_single_salary_endpoint():
    jobs = [
        make_job("1", salary_min=500000),
        make_job("2", salary_max=700000),
    ]

    result = analyze_salary(jobs)

    assert result.records_with_salary == 2
    assert result.minimum == 500000
    assert result.maximum == 700000
    assert result.average == 600000


def test_negative_salary_is_ignored():
    jobs = [
        make_job("1", -500000, 700000),
        make_job("2", 400000, 600000),
    ]

    result = analyze_salary(jobs)

    assert result.records_with_salary == 1
    assert result.minimum == 400000
    assert result.maximum == 600000


def test_mixed_currencies_are_not_combined():
    jobs = [
        make_job("1", 500000, 700000, "INR"),
        make_job("2", 600000, 800000, "INR"),
        make_job("3", 10000, 20000, "USD"),
    ]

    result = analyze_salary(jobs)

    assert result.currency == "INR"
    assert result.records_with_salary == 2
    assert result.minimum == 500000
    assert result.maximum == 800000
