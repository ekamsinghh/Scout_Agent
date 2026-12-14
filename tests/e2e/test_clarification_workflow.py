

import json
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

from langgraph.types import Command

from talent_scout.agent import nodes
from talent_scout.agent.graph import build_graph


def fake_jobs(payload):
    return [
        {
            "job_id": str(i),
            "title": "Python Developer",
            "company": f"Company {i}",
            "location": "Bengaluru",
            "description": "Python, SQL and Django development",
            "created": "2026-12-14",
            "salary_min": 500000,
            "salary_max": 800000,
            "redirect_url": f"https://example.com/jobs/{i}",
        }
        for i in range(10)
    ]


def test_clarification_resume_completes_workflow(
    monkeypatch,
    tmp_path,
):
    monkeypatch.setattr(
        nodes,
        "search_jobs",
        Mock(invoke=fake_jobs),
    )

    monkeypatch.setattr(
        nodes,
        "get_settings",
        lambda: SimpleNamespace(
            report_output_dir=str(tmp_path),
            min_job_results=10,
            max_search_retries=2,
            max_batch_concurrency=3,
        ),
    )

    app = build_graph()

    config = {
        "configurable": {
            "thread_id": "clarification-e2e",
        },
        "max_concurrency": 3,
    }

    # Start without location to trigger clarification.
    paused = app.invoke(
        {"role": "Python Developer"},
        config=config,
    )

    assert paused["__interrupt__"]
    assert paused["__interrupt__"][0].value["missing_fields"] == [
        "location"
    ]

    # Resume with the missing location.
    resumed = app.invoke(
        Command(resume={"location": "Bengaluru"}),
        config=config,
    )

    assert resumed["status"] == "completed"
    assert resumed["export_status"] == "completed"

    assert resumed["request"].role == "Python Developer"
    assert resumed["request"].location == "Bengaluru"

    assert resumed["market_analysis"].total_jobs == 10
    assert resumed["report"] is not None

    # Verify exported report files.
    json_path = Path(resumed["report_json_path"])
    markdown_path = Path(resumed["report_markdown_path"])

    assert json_path.exists()
    assert markdown_path.exists()

    json_data = json.loads(
        json_path.read_text(encoding="utf-8")
    )

    assert json_data["analysis"]["total_jobs"] == 10
    assert len(json_data["jobs"]) == 10

    markdown = markdown_path.read_text(encoding="utf-8")

    assert "Python Developer" in markdown
    assert "Bengaluru" in markdown
