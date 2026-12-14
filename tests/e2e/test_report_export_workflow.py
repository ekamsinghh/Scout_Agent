
import json
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

from talent_scout.agent import nodes
from talent_scout.agent.graph import build_graph


def make_jobs(count):
    return [
        {
            "job_id": str(i),
            "title": "Python Developer",
            "company": f"Company {i}",
            "description": "Python, SQL, Django and AWS required",
        }
        for i in range(count)
    ]


def test_complete_workflow_generates_json_and_markdown(
    monkeypatch,
    tmp_path,
):
    # Mock the external jobs API.
    jobs = make_jobs(450)

    monkeypatch.setattr(
        nodes,
        "search_jobs",
        Mock(invoke=lambda _: jobs),
    )

    # Direct generated reports into pytest's temporary directory.
    monkeypatch.setattr(
        nodes,
        "get_settings",
        lambda: SimpleNamespace(
            report_output_dir=str(tmp_path),
            min_job_results=10,
            max_search_retries=2,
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
                "thread_id": "report-export-e2e",
            },
            "max_concurrency": 3,
        },
    )

    # Verify the complete workflow.
    assert result["status"] == "completed"
    assert result["export_status"] == "completed"
    assert result["report"] is not None

    # Verify all 450 jobs were analyzed.
    assert result["market_analysis"].total_jobs == 450
    assert len(result["processed_jobs"]) == 450
    assert len(result["completed_batch_ids"]) == 3

    # Verify both exported files exist.
    json_path = Path(result["report_json_path"])
    markdown_path = Path(result["report_markdown_path"])

    assert json_path.exists()
    assert markdown_path.exists()

    # Verify JSON content.
    json_data = json.loads(
        json_path.read_text(encoding="utf-8")
    )

    assert json_data["analysis"]["total_jobs"] == 450
    assert len(json_data["jobs"]) == 450

    # Verify Markdown content.
    markdown_content = markdown_path.read_text(
        encoding="utf-8"
    )

    assert "Python Developer" in markdown_content
    assert "Bengaluru" in markdown_content
    assert "450" in markdown_content
