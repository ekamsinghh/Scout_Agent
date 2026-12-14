
from talent_scout.agent.nodes import deduplicate_jobs
from talent_scout.schemas.job import JobPosting


def make_job(job_id: str) -> JobPosting:
    return JobPosting(
        job_id=job_id,
        title="Python Developer",
        company="Test Company",
        location="Bengaluru",
        description="Python development role",
        created="2026-12-14",
        salary_min=500000,
        salary_max=800000,
        redirect_url=f"https://example.com/jobs/{job_id}",
    )


def test_removes_duplicate_jobs():
    jobs = [
        make_job("1"),
        make_job("2"),
        make_job("1"),
    ]

    result = deduplicate_jobs([], jobs)

    assert len(result) == 2
    assert {job.job_id for job in result} == {"1", "2"}


def test_accumulates_jobs_across_attempts():
    existing = [
        make_job("1"),
        make_job("2"),
    ]

    new = [
        make_job("2"),
        make_job("3"),
    ]

    result = deduplicate_jobs(existing, new)

    assert len(result) == 3
    assert {job.job_id for job in result} == {"1", "2", "3"}


def test_empty_new_results_preserve_existing_jobs():
    existing = [
        make_job("1"),
        make_job("2"),
    ]

    result = deduplicate_jobs(existing, [])

    assert len(result) == 2


def test_empty_job_lists_return_empty_list():
    assert deduplicate_jobs([], []) == []
