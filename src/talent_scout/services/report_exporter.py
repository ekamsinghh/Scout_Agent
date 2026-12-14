from pathlib import Path
from typing import Any

from talent_scout.schemas.report import MarketScoutReport


def export_report_json(
    report: MarketScoutReport,
    output_path: str | Path,
) -> Path:
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        report.model_dump_json(indent=2),
        encoding="utf-8",
    )
    return path


def _value(value: Any) -> str:
    if value is None:
        return "Not available"
    if isinstance(value, float):
        return f"{value:,.2f}"
    return str(value)


def export_report_markdown(
    report: MarketScoutReport,
    output_path: str | Path,
) -> Path:
    data = report.model_dump(mode="json")
    analysis = data["analysis"]
    salary = analysis.get("salary_analysis") or {}
    notes = data.get("run_notes") or {}
    recommendations = data.get("recommendations")
    outlook = data.get("hiring_outlook")

    lines = [
        "# Talent Market Scout Report",
        "",
        f"**Generated:** {data.get('generated_at', 'Not available')}",
        "",
        "## Search Criteria",
        "",
        f"- **Role:** {data['search_request'].get('role', 'Not specified')}",
        f"- **Location:** {data['search_request'].get('location', 'Not specified')}",
        "",
        "## Executive Summary",
        "",
        data.get("summary") or analysis.get("demand_summary", "No summary available."),
        "",
        "## Market Analysis",
        "",
        f"- **Postings analysed:** {analysis.get('total_jobs', 0)}",
        f"- **Unique employers:** {analysis.get('unique_companies', 0)}",
        f"- **Salary disclosure:** {_value(salary.get('salary_disclosure_percentage'))}%",
        (
            f"- **Salary records:** {salary.get('records_with_salary', 0)} "
            f"of {salary.get('sample_size', 0)}"
        ),
        f"- **Currency:** {_value(salary.get('currency'))}",
        f"- **Minimum annual salary:** {_value(salary.get('minimum'))}",
        f"- **Maximum annual salary:** {_value(salary.get('maximum'))}",
        f"- **Median annual salary:** {_value(salary.get('median'))}",
        (
            f"- **Middle 50% salary range:** "
            f"{_value(salary.get('middle_50_minimum'))} – "
            f"{_value(salary.get('middle_50_maximum'))}"
        ),
        "",
        "### Top Employers",
        "",
    ]

    employers = analysis.get("top_employers", [])
    if employers:
        lines.extend(f"- {item['company']}: {item['count']} postings" for item in employers)
    else:
        lines.append("No employer data available.")

    lines.extend(["", "### Most Requested Skills", ""])

    skills = analysis.get("top_skills", [])
    if skills:
        lines.extend(
            f"- **{item['skill']}** — {item['count']} postings ({item['percentage']:.1f}%)"
            for item in skills
        )
    else:
        lines.append("No skill data available.")
    lines.extend(["", "### Market Insights", ""])

    market_insights = analysis.get("market_insights", [])
    if market_insights:
        lines.extend(f"- {item}" for item in market_insights)
    else:
        lines.append("No additional market insights available.")
    lines.extend(["", "## Evidence-backed Insights", ""])

    insights = data.get("insights", [])
    if insights:
        for item in insights:
            lines.extend(
                [
                    f"### {item['finding']}",
                    "",
                    f"- **Confidence:** {item['confidence']}",
                    f"- **Posting evidence:** {item['evidence_count']}",
                    f"- **Rationale:** {item['rationale']}",
                    "",
                ]
            )
    else:
        lines.extend(["No insights available.", ""])

    lines.extend(["## Hiring Recommendations", ""])

    if recommendations:
        lines.extend(
            [
                f"- **Suggested job title:** {recommendations['suggested_title']}",
                f"- **Suggested salary band:** {recommendations['salary_band']}",
                "- **Skills to include in the job description:**",
            ]
        )
        lines.extend(
            f"  - {skill}" for skill in recommendations.get("top_skills_for_job_description", [])
        )
    else:
        lines.append("Recommendations unavailable.")

    lines.extend(["", "## Hiring Outlook", ""])

    if outlook:
        lines.extend(
            [
                f"**{outlook['classification']}**",
                "",
                outlook["reason"],
            ]
        )
    else:
        lines.append("Hiring outlook unavailable.")

    lines.extend(["", "## Run Notes", ""])

    lines.append(f"- **Postings analysed:** {notes.get('postings_analysed', 0)}")
    lines.extend(["", "### Clarification Questions", ""])

    questions = notes.get("questions_asked", [])
    if questions:
        lines.extend(f"- {question}" for question in questions)
    else:
        lines.append("No clarification questions were required.")

    lines.extend(["", "### Clarification Answers", ""])

    answers = notes.get("clarification_answers", {})
    if answers:
        lines.extend(f"- **{key}:** {value}" for key, value in answers.items())
    else:
        lines.append("No clarification answers recorded.")

    lines.extend(["", "### Assumptions", ""])

    assumptions = notes.get("assumptions", [])
    if assumptions:
        lines.extend(f"- {item}" for item in assumptions)
    else:
        lines.append("No assumptions recorded.")

    lines.extend(["", "## Job Listings", ""])

    jobs = data.get("jobs") or []

    if jobs:
        for index, job in enumerate(jobs, start=1):
            lines.extend(
                [
                    f"### {index}. {job.get('title', 'Untitled role')}",
                    "",
                    f"- **Company:** {job.get('company', 'Not available')}",
                    f"- **Location:** {job.get('location', 'Not available')}",
                    (
                        f"- **Salary:** {_value(job.get('salary_min'))} – "
                        f"{_value(job.get('salary_max'))}"
                    ),
                    f"- **Source:** {job.get('source', 'Not available')}",
                    "",
                ]
            )
    else:
        lines.append("None")

    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
