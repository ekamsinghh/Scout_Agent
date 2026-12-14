from unittest.mock import Mock

from talent_scout.agent import nodes
from talent_scout.agent.nodes import broaden_search_node, route_after_fetch
from talent_scout.schemas.search import JobSearchRequest


def test_first_retry_removes_experience_filter():
    request = JobSearchRequest(
        role="Python Developer",
        location="Bengaluru",
        experience_level="senior",
    )

    result = broaden_search_node(
        {
            "request": request,
            "retry_count": 0,
        }
    )

    assert result["request"].experience_level is None
    assert result["retry_count"] == 1


def test_second_retry_broadens_role():
    request = JobSearchRequest(
        role="Python Developer",
        location="Bengaluru",
        experience_level="senior",
    )

    result = broaden_search_node(
        {
            "request": request,
            "retry_count": 1,
        }
    )

    assert result["request"].role == "Python Developer jobs"
    assert result["retry_count"] == 2


def test_no_more_than_two_retries():
    request = JobSearchRequest(
        role="Python Developer",
        location="Bengaluru",
    )

    result = broaden_search_node(
        {
            "request": request,
            "retry_count": 2,
        }
    )

    assert result["status"] == "search_complete"


def test_route_to_broaden_when_results_are_insufficient(monkeypatch):
    monkeypatch.setattr(
        nodes,
        "get_settings",
        lambda: Mock(min_job_results=10, max_search_retries=2),
    )

    assert (
        route_after_fetch(
            {
                "jobs": [1, 2, 3],
                "retry_count": 0,
                "status": "jobs_fetched",
            }
        )
        == "broaden"
    )


def test_route_to_prepare_when_results_are_sufficient(monkeypatch):
    monkeypatch.setattr(
        nodes,
        "get_settings",
        lambda: Mock(min_job_results=10, max_search_retries=2),
    )

    assert (
        route_after_fetch(
            {
                "jobs": list(range(10)),
                "retry_count": 0,
                "status": "jobs_fetched",
            }
        )
        == "prepare"
    )
