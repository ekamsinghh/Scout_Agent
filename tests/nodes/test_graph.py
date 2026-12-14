
from langgraph.types import Command

from talent_scout.agent import nodes
from talent_scout.agent.graph import build_graph
from talent_scout.agent.nodes import initialize_node
from unittest.mock import Mock

def fake_jobs(payload):
    return [
        {
            "job_id": str(i),
            "title": "Python Developer",
            "company": "Test Company",
            "location": "Bengaluru",
            "description": "Python development role",
            "created": "2026-12-14",
            "salary_min": 500000,
            "salary_max": 800000,
            "redirect_url": f"https://example.com/jobs/{i}",
        }
        for i in range(10)
    ]

def test_initialize_node():
    result = initialize_node({"jobs": [], "errors": []})

    assert result["status"] == "initialized"
    assert result["jobs"] == []
    assert result["errors"] == []


def test_graph_invocation_with_complete_input(monkeypatch):
    monkeypatch.setattr(
        nodes,
        "search_jobs",
        Mock(invoke=fake_jobs),
    )

    app = build_graph()

    result = app.invoke(
        {
            "role": "Python Developer",
            "location": "Bengaluru",
        },
        config={"configurable": {"thread_id": "complete-input"}},
    )

    assert result["status"] == "analysis_complete"
    assert result["request"].role == "Python Developer"
    assert result["request"].location == "Bengaluru"


def test_clarification_interrupt_and_resume(monkeypatch):
    monkeypatch.setattr(
        nodes,
        "search_jobs",
        Mock(invoke=fake_jobs),
    )

    app = build_graph()
    config = {"configurable": {"thread_id": "clarification-test"}}

    paused = app.invoke(
        {"role": "Python Developer"},
        config=config,
    )

    assert paused["__interrupt__"]
    assert paused["__interrupt__"][0].value["missing_fields"] == [
        "location"
    ]

    resumed = app.invoke(
        Command(resume={"location": "Bengaluru"}),
        config=config,
    )

    assert resumed["status"] == "analysis_complete"
    assert resumed["request"].role == "Python Developer"
    assert resumed["request"].location == "Bengaluru"


def test_graph_compiles_with_checkpointer():
    app = build_graph()

    assert app.checkpointer is not None
