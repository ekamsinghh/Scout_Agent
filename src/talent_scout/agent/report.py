from datetime import UTC, datetime

from talent_scout.analysis.market import analyze_market
from talent_scout.schemas.analysis import MarketAnalysis
from talent_scout.schemas.job import JobPosting
from talent_scout.schemas.report import (
    EvidenceInsight,
    HiringOutlook,
    HiringRecommendations,
    MarketScoutReport,
    RunNotes,
)
from talent_scout.schemas.search import JobSearchRequest


def _confidence(evidence_count: int) -> tuple[str, str]:
    """Assign confidence using the number of supporting job postings."""
    if evidence_count >= 20:
        return "High", "Supported by at least 20 job postings."
    if evidence_count >= 5:
        return "Medium", "Supported by 5–19 job postings."
    return "Low", "Fewer than 5 job postings support this finding."


def _build_insights(analysis: MarketAnalysis) -> list[EvidenceInsight]:
    """Create findings with traceable posting counts."""
    insights = []

    if analysis.total_jobs:
        confidence, rationale = _confidence(analysis.total_jobs)
        insights.append(
            EvidenceInsight(
                finding=(
                    f"Analysed {analysis.total_jobs} job postings "
                    f"from {analysis.unique_companies} unique employers."
                ),
                confidence=confidence,
                evidence_count=analysis.total_jobs,
                rationale=rationale,
            )
        )

    for skill in analysis.top_skills[:5]:
        confidence, rationale = _confidence(skill.count)
        insights.append(
            EvidenceInsight(
                finding=(
                    f"{skill.skill} appears in {skill.count} postings "
                    f"({skill.percentage:.1f}% of the sample)."
                ),
                confidence=confidence,
                evidence_count=skill.count,
                rationale=rationale,
            )
        )

    salary = analysis.salary_analysis
    if salary.records_with_salary:
        confidence, rationale = _confidence(salary.records_with_salary)
        insights.append(
            EvidenceInsight(
                finding=(
                    f"Salary was disclosed in {salary.records_with_salary} of "
                    f"{salary.sample_size} postings "
                    f"({salary.salary_disclosure_percentage:.1f}%)."
                ),
                confidence=confidence,
                evidence_count=salary.records_with_salary,
                rationale=rationale,
            )
        )

    return insights


def _build_recommendations(
    request: JobSearchRequest,
    analysis: MarketAnalysis,
) -> HiringRecommendations:
    salary = analysis.salary_analysis

    if (
        salary.middle_50_minimum is not None
        and salary.middle_50_maximum is not None
        and salary.currency
    ):
        salary_band = (
            f"{salary.currency} {salary.middle_50_minimum:,.0f}–"
            f"{salary.middle_50_maximum:,.0f} annually "
            "(observed middle 50% of salary midpoint estimates)"
        )
    else:
        salary_band = (
            "Insufficient comparable salary data; validate compensation "
            "with additional market sources."
        )

    return HiringRecommendations(
        suggested_title=request.role,
        salary_band=salary_band,
        top_skills_for_job_description=[skill.skill for skill in analysis.top_skills[:10]],
    )


def _build_hiring_outlook(analysis: MarketAnalysis) -> HiringOutlook:
    """Apply transparent sample-based heuristics, not a labour-market forecast."""
    total = analysis.total_jobs
    companies = analysis.unique_companies

    if total < 5:
        return HiringOutlook(
            classification="Hard to fill",
            reason=(
                "Fewer than 5 relevant postings were retrieved. This is a "
                "low-volume sample and does not establish actual talent scarcity."
            ),
        )

    employer_concentration = (
        analysis.top_employers[0].count / total if analysis.top_employers else 0
    )

    if companies >= 10 and employer_concentration < 0.30:
        return HiringOutlook(
            classification="Favourable",
            reason=(
                f"The sample spans {companies} employers, with no single "
                "employer contributing 30% or more of postings. This is a "
                "sample-distribution indicator, not a measure of available talent."
            ),
        )

    if companies <= 3 or employer_concentration >= 0.50:
        return HiringOutlook(
            classification="Hard to fill",
            reason=(
                f"The sample contains {companies} employers and the largest "
                f"employer accounts for {employer_concentration:.1%} of postings. "
                "This concentration is a caution signal, not proof of talent scarcity."
            ),
        )

    return HiringOutlook(
        classification="Competitive",
        reason=(
            f"The sample contains {total} postings across {companies} employers. "
            "The available posting data does not establish a clearly favourable "
            "or highly concentrated market."
        ),
    )


def generate_market_report(
    request: JobSearchRequest,
    jobs: list[JobPosting],
    analysis: MarketAnalysis | None = None,
    questions_asked: list[str] | None = None,
    clarification_answers: dict[str, str] | None = None,
    assumptions: list[str] | None = None,
) -> MarketScoutReport:
    """Generate a validated, evidence-backed market research report."""

    final_analysis = analysis or analyze_market(jobs)

    return MarketScoutReport(
        search_request=request,
        analysis=final_analysis,
        jobs=jobs,
        generated_at=datetime.now(UTC).isoformat(),
        summary=(
            f"Analysed {final_analysis.total_jobs} postings for "
            f"{request.role} in {request.location}, representing "
            f"{final_analysis.unique_companies} unique employers. "
            f"{final_analysis.demand_summary}"
        ),
        insights=_build_insights(final_analysis),
        recommendations=_build_recommendations(request, final_analysis),
        hiring_outlook=_build_hiring_outlook(final_analysis),
        run_notes=RunNotes(
            questions_asked=questions_asked or [],
            clarification_answers=clarification_answers or {},
            postings_analysed=final_analysis.total_jobs,
            assumptions=assumptions
            or [
                "Confidence thresholds: High >=20, Medium 5–19, Low <5 supporting postings.",
                "Salary recommendations use annualized salary midpoint estimates.",
                (
                    "Hiring outlook is a heuristic based on retrieved posting volume "
                    "and employer concentration, not a direct measure of talent supply."
                ),
            ],
        ),
    )
