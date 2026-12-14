
import pytest

from talent_scout.analysis.batching import (
    create_job_batches,
    validate_batch_coverage,
)
from talent_scout.schemas.job import JobPosting


def make_jobs(count: int) -> list[JobPosting]:
    return [
        JobPosting(
            job_id=str(index),
            title=f"Developer {index}",
            company="Acme",
        )
        for index in range(count)
    ]


def test_empty_jobs():
    assert create_job_batches([]) == []


def test_jobs_smaller_than_batch_size():
    jobs = make_jobs(50)

    batches = create_job_batches(jobs)

    assert len(batches) == 1
    assert len(batches[0]) == 50


def test_exactly_200_jobs():
    jobs = make_jobs(200)

    batches = create_job_batches(jobs)

    assert len(batches) == 1
    assert len(batches[0]) == 200


def test_more_than_200_jobs():
    jobs = make_jobs(450)

    batches = create_job_batches(jobs)

    assert len(batches) == 3
    assert [len(batch) for batch in batches] == [200, 200, 50]


def test_batching_preserves_all_jobs():
    jobs = make_jobs(550)

    batches = create_job_batches(jobs)

    assert validate_batch_coverage(jobs, batches)


def test_invalid_batch_size():
    with pytest.raises(ValueError):
        create_job_batches(make_jobs(10), batch_size=0)


def test_detects_missing_job():
    jobs = make_jobs(10)
    batches = create_job_batches(jobs)

    batches[0].pop()

    assert not validate_batch_coverage(jobs, batches)


def test_detects_duplicate_job():
    jobs = make_jobs(10)
    batches = create_job_batches(jobs)

    batches[0].append(jobs[0])

    assert not validate_batch_coverage(jobs, batches)


def test_custom_batch_size():
    jobs = make_jobs(25)

    batches = create_job_batches(jobs, batch_size=10)

    assert [len(batch) for batch in batches] == [10, 10, 5]
