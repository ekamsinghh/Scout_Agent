
import json

from talent_scout.schemas.analysis import MarketAnalysis
from talent_scout.schemas.report import MarketScoutReport
from talent_scout.schemas.search import JobSearchRequest
from talent_scout.services.report_exporter import (
    export_report_json,
    export_report_markdown,
)


def make_report():
    request = JobSearchRequest.model_construct(
        role="Python Developer",
        location="Bengaluru",
    )

    analysis = MarketAnalysis.model_construct(
        total_jobs=2,
        market_insights=["Python skills are in demand."],
    )

    return MarketScoutReport.model_construct(
        search_request=request,
        analysis=analysis,
        jobs=[],
        generated_at="2026-12-14T10:00:00+00:00",
    )


def test_export_report_json(tmp_path):
    report = make_report()
    output = tmp_path / "reports" / "report.json"

    result = export_report_json(report, output)

    assert result.exists()

    data = json.loads(result.read_text(encoding="utf-8"))

    assert data["search_request"]["role"] == "Python Developer"
    assert data["analysis"]["total_jobs"] == 2


def test_export_report_markdown(tmp_path):
    report = make_report()
    output = tmp_path / "reports" / "report.md"

    result = export_report_markdown(report, output)

    assert result.exists()

    content = result.read_text(encoding="utf-8")

    assert "# Talent Market Scout Report" in content
    assert "## Search Criteria" in content
    assert "## Market Analysis" in content
    assert "Python Developer" in content
    assert "Python skills are in demand." in content


def test_export_empty_jobs(tmp_path):
    report = make_report()
    output = tmp_path / "empty.md"

    export_report_markdown(report, output)

    content = output.read_text(encoding="utf-8")

    assert "## Job Listings" in content
    assert "None" in content
