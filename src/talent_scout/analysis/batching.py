
from talent_scout.schemas.job import JobPosting


DEFAULT_BATCH_SIZE = 200


def create_job_batches(
    jobs: list[JobPosting],
    batch_size: int = DEFAULT_BATCH_SIZE,
) -> list[list[JobPosting]]:
    """Split jobs into batches without losing or duplicating records."""

    if batch_size <= 0:
        raise ValueError("batch_size must be greater than zero")

    return [
        jobs[index:index + batch_size]
        for index in range(0, len(jobs), batch_size)
    ]


def validate_batch_coverage(
    original_jobs: list[JobPosting],
    batches: list[list[JobPosting]],
) -> bool:
    """Ensure every original job appears exactly once across all batches."""

    original_ids = [job.job_id for job in original_jobs]
    batched_ids = [
        job.job_id
        for batch in batches
        for job in batch
    ]

    return (
        len(original_ids) == len(batched_ids)
        and len(set(original_ids)) == len(original_ids)
        and len(set(batched_ids)) == len(batched_ids)
        and set(original_ids) == set(batched_ids)
    )
