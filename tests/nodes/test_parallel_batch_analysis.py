from talent_scout.agent.nodes import (
    aggregate_batches_node,
    analyze_batch_node,
    prepare_batches_node,
)
from talent_scout.schemas.job import JobPosting


def make_jobs(count):
    return [
        JobPosting(
            job_id=str(i),
            title="Python Developer",
            company=f"Company {i}",
            description="Python and SQL required",
        )
        for i in range(count)
    ]


def test_prepare_batches_splits_large_job_list():
    jobs = make_jobs(450)

    result = prepare_batches_node({"jobs": jobs})

    assert len(result["batches"]) == 3
    assert [len(batch) for batch in result["batches"]] == [200, 200, 50]


def test_analyze_batch_processes_jobs():
    jobs = make_jobs(5)

    result = analyze_batch_node(
        {
            "batch_id": 0,
            "batch_jobs": jobs,
        }
    )

    assert len(result["processed_jobs"]) == 5
    assert result["completed_batch_ids"] == [0]
    assert all(job.extracted_skills for job in result["processed_jobs"])


def test_aggregate_batches_validates_and_analyzes():
    jobs = make_jobs(5)

    batch_result = analyze_batch_node(
        {
            "batch_id": 0,
            "batch_jobs": jobs,
        }
    )

    state = {
        "jobs": jobs,
        "batches": [jobs],
        "processed_jobs": batch_result["processed_jobs"],
        "completed_batch_ids": [0],
        "batch_errors": [],
        "errors": [],
    }

    result = aggregate_batches_node(state)

    assert result["status"] == "analysis_complete"
    assert result["market_analysis"].total_jobs == 5


def test_aggregate_batches_detects_missing_jobs():
    jobs = make_jobs(5)

    result = aggregate_batches_node(
        {
            "jobs": jobs,
            "batches": [jobs],
            "processed_jobs": jobs[:3],
            "completed_batch_ids": [0],
            "batch_errors": [],
            "errors": [],
        }
    )

    assert result["status"] == "analysis_failed"


def test_aggregate_batches_detects_failed_batch():
    jobs = make_jobs(5)

    result = aggregate_batches_node(
        {
            "jobs": jobs,
            "batches": [jobs],
            "processed_jobs": [],
            "completed_batch_ids": [],
            "batch_errors": [{"batch_id": 0, "error": "Test failure"}],
            "errors": [],
        }
    )

    assert result["status"] == "analysis_failed"
    assert any("Test failure" in error for error in result["errors"])
