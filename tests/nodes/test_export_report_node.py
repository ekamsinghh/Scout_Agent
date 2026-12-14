from unittest.mock import Mock

from talent_scout.agent.nodes import export_report_node


def test_export_report_node_success(monkeypatch, tmp_path):
    from talent_scout.agent import nodes

    report = Mock()

    monkeypatch.setattr(
        nodes,
        "get_settings",
        lambda: Mock(report_output_dir=str(tmp_path)),
    )

    monkeypatch.setattr(
        nodes,
        "export_report_json",
        lambda report, path: path,
    )

    monkeypatch.setattr(
        nodes,
        "export_report_markdown",
        lambda report, path: path,
    )

    result = export_report_node({"report": report})

    assert result["export_status"] == "completed"
    assert result["status"] == "completed"
    assert result["report_json_path"].endswith(
        "market_scout_report.json"
    )
    assert result["report_markdown_path"].endswith(
        "market_scout_report.md"
    )


def test_export_report_node_missing_report():
    result = export_report_node({})

    assert result["export_status"] == "failed"
    assert "report_json_path" not in result


def test_export_report_node_failure(monkeypatch, tmp_path):
    from talent_scout.agent import nodes

    monkeypatch.setattr(
        nodes,
        "get_settings",
        lambda: Mock(report_output_dir=str(tmp_path)),
    )

    monkeypatch.setattr(
        nodes,
        "export_report_json",
        Mock(side_effect=OSError("Disk unavailable")),
    )

    result = export_report_node({"report": Mock()})

    assert result["export_status"] == "failed"
    assert result["status"] == "export_failed"