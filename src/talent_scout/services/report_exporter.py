
import json
from pathlib import Path
from typing import Any

from talent_scout.schemas.report import MarketScoutReport


def export_report_json(
    report: MarketScoutReport,
    output_path: str | Path,
) -> Path:
    """Export a market scout report as formatted JSON."""
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    data = report.model_dump(mode="json")

    path.write_text(
        json.dumps(data, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    return path


def _format_markdown_value(value: Any, indent: int = 0) -> list[str]:
    """Convert nested report data into readable Markdown."""
    prefix = " " * indent

    if isinstance(value, dict):
        lines = []
        for key, item in value.items():
            heading = key.replace("_", " ").title()

            if isinstance(item, (dict, list)):
                lines.append(f"{prefix}- **{heading}:**")
                lines.extend(_format_markdown_value(item, indent + 2))
            else:
                lines.append(
                    f"{prefix}- **{heading}:** "
                    f"{item if item is not None else 'Not available'}"
                )
        return lines

    if isinstance(value, list):
        if not value:
            return [f"{prefix}- None"]

        lines = []
        for item in value:
            if isinstance(item, (dict, list)):
                lines.extend(_format_markdown_value(item, indent))
            else:
                lines.append(f"{prefix}- {item}")
        return lines

    return [f"{prefix}{value}"]


def export_report_markdown(
    report: MarketScoutReport,
    output_path: str | Path,
) -> Path:
    """Export a market scout report as readable Markdown."""
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    data = report.model_dump(mode="json")

    sections = [
        "# Talent Market Scout Report",
        "",
        f"**Generated at:** {data.get('generated_at', 'Not available')}",
        "",
    ]

    section_titles = {
        "search_request": "Search Criteria",
        "analysis": "Market Analysis",
        "jobs": "Job Listings",
    }

    for key, title in section_titles.items():
        sections.extend([f"## {title}", ""])
        sections.extend(_format_markdown_value(data.get(key, {})))
        sections.append("")

    path.write_text("\n".join(sections), encoding="utf-8")

    return path
