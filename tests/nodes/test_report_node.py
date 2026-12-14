from unittest.mock import Mock

from talent_scout.agent import nodes
from talent_scout.agent.graph import build_graph
from talent_scout.schemas.analysis import (
    MarketAnalysis,
    SalaryAnalysis,
)
from talent_scout.schemas.search import JobSearchRequest


def make_request():
    return JobSearchRequest(
        role="Python Developer",
        location="Bengaluru",
    )


def make_analysis():
    return MarketAnalysis(
        total_jobs=1,
        unique_companies=1,
        salary_analysis=SalaryAnalysis(
            sample_size=1,
            records_with_salary=1,
        ),
    )


def test_generate_report_node_success():

    monkeypatch_state = {
        "request": make_request(),
        "market_analysis": make_analysis(),
        "processed_jobs": [],
        "errors": [],
    }

    result = nodes.generate_report_node(monkeypatch_state)

    assert result["status"] == "completed"
    assert result["report"] is not None


def test_generate_report_node_missing_request():
    result = nodes.generate_report_node(
        {
            "market_analysis": make_analysis(),
            "errors": [],
        }
    )

    assert result["status"] == "report_failed"
    assert result["errors"]


def test_generate_report_node_missing_analysis():
    result = nodes.generate_report_node(
        {
            "request": make_request(),
            "errors": [],
        }
    )

    assert result["status"] == "report_failed"
    assert result["errors"]


def test_route_after_aggregation_success():
    assert (
        nodes.route_after_aggregation(
            {
                "status": "analysis_complete",
            }
        )
        == "generate_report"
    )


def test_route_after_aggregation_failure():
    assert (
        nodes.route_after_aggregation(
            {
                "status": "analysis_failed",
            }
        )
        == "complete"
    )


def test_graph_contains_report_after_analysis(monkeypatch):
    monkeypatch.setattr(
        nodes,
        "search_jobs",
        Mock(
            invoke=lambda _: [
                {
                    "job_id": "1",
                    "title": "Python Developer",
                    "company": "Acme",
                    "description": "Python and SQL",
                }
            ]
        ),
    )

    app = build_graph()

    result = app.invoke(
        {
            "role": "Python Developer",
            "location": "Bengaluru",
        },
        config={
            "configurable": {
                "thread_id": "report-generation-test",
            }
        },
    )

    assert result["status"] == "completed"
    assert result["report"] is not None
    assert result["report"].analysis.total_jobs == 1
    assert result["report"].search_request.role == "Python Developer jobs"
    assert result["report"].search_request.location == "Bengaluru"
