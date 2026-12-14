
from unittest.mock import Mock

from talent_scout.agent import nodes
from talent_scout.agent.graph import build_graph


def test_job_search_failure_is_handled_gracefully(monkeypatch):
    def raise_api_error(_):
        raise RuntimeError("Simulated Adzuna API failure")

    monkeypatch.setattr(
        nodes,
        "search_jobs",
        Mock(invoke=raise_api_error),
    )

    app = build_graph()

    result = app.invoke(
        {
            "role": "Python Developer",
            "location": "Bengaluru",
        },
        config={
            "configurable": {
                "thread_id": "failure-e2e",
            }
        },
    )

    assert result["status"] == "failed"
    assert result["jobs"] == []
    assert result.get("report") is None
    assert result["errors"]

    assert any(
        "Simulated Adzuna API failure" in error
        for error in result["errors"]
    )
