
import pytest
from pydantic import ValidationError

from talent_scout.schemas.job import JobPosting
from talent_scout.tools import job_search_tool


class FakeAdzunaClient:
    def search_jobs(self, request):
        assert request.role == "Python Developer"
        assert request.location == "Bengaluru"

        return [
            JobPosting(
                job_id="123",
                title="Python Developer",
                company="Example Ltd",
                location="Bengaluru",
            )
        ]


def test_search_jobs_tool_invocation(monkeypatch):
    monkeypatch.setattr(
        job_search_tool,
        "AdzunaClient",
        FakeAdzunaClient,
    )

    result = job_search_tool.search_jobs.invoke(
        {
            "role": "Python Developer",
            "location": "Bengaluru",
        }
    )

    assert len(result) == 1
    assert result[0]["job_id"] == "123"
    assert result[0]["title"] == "Python Developer"


def test_search_jobs_tool_invalid_input():
    with pytest.raises(ValidationError):
        job_search_tool.search_jobs.invoke(
            {
                "role": "A",
                "location": "Bengaluru",
            }
        )


def test_search_jobs_tool_schema():
    schema = job_search_tool.search_jobs.args_schema

    assert "role" in schema.model_fields
    assert "location" in schema.model_fields
    assert "results_per_page" in schema.model_fields
