from unittest.mock import Mock

from talent_scout.agent import nodes
from talent_scout.schemas.search import JobSearchRequest


def test_fetch_jobs_success(monkeypatch):
    def fake_invoke(payload):
        assert payload["role"] == "Python Developer"
        assert payload["location"] == "Bengaluru"

        return [
            {
                "job_id": "123",
                "title": "Python Developer",
                "company": "Example Ltd",
                "location": "Bengaluru",
            }
        ]

    monkeypatch.setattr(
        nodes,
        "search_jobs",
        Mock(invoke=fake_invoke),
    )

    result = nodes.fetch_jobs_node(
        {
            "request": JobSearchRequest(
                role="Python Developer",
                location="Bengaluru",
            ),
            "errors": [],
        }
    )

    assert result["status"] == "jobs_fetched"
    assert len(result["jobs"]) == 1
    assert result["jobs"][0].job_id == "123"


def test_fetch_jobs_api_failure(monkeypatch):
    def fake_invoke(payload):
        raise RuntimeError("Adzuna API unavailable")

    monkeypatch.setattr(
        nodes,
        "search_jobs",
        Mock(invoke=fake_invoke),
    )

    result = nodes.fetch_jobs_node(
        {
            "request": JobSearchRequest(
                role="Python Developer",
                location="Bengaluru",
            ),
            "errors": [],
        }
    )

    assert result["status"] == "failed"
    assert result["jobs"] == []
    assert "Adzuna API unavailable" in result["errors"][0]


def test_fetch_jobs_missing_request():
    result = nodes.fetch_jobs_node({"errors": []})

    assert result["status"] == "failed"
    assert result["jobs"] == []
    assert "Job search request is missing." in result["errors"]
