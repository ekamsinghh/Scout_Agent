from collections import Counter

from talent_scout.analysis.salary import analyze_salary
from talent_scout.analysis.skills import (
    analyze_skill_demand,
    extract_skills_from_jobs,
)
from talent_scout.schemas.analysis import (
    EmployerDemand,
    MarketAnalysis,
)
from talent_scout.schemas.job import JobPosting


def analyze_market(
    jobs: list[JobPosting],
    top_skills: int = 20,
    top_employers: int = 10,
) -> MarketAnalysis:
    """Build a structured overview of the job market."""

    total_jobs = len(jobs)

    companies = {
        job.company.strip().casefold() for job in jobs if job.company and job.company.strip()
    }

    company_names = Counter(
        job.company.strip() for job in jobs if job.company and job.company.strip()
    )

    employer_demand = [
        EmployerDemand(company=name, count=count)
        for name, count in company_names.most_common(top_employers)
    ]

    enriched_jobs = extract_skills_from_jobs(jobs)
    skill_demand = analyze_skill_demand(enriched_jobs, top_n=top_skills)
    salary_analysis = analyze_salary(enriched_jobs)

    if skill_demand:
        top_skill = skill_demand[0]
        demand_summary = (
            f"{top_skill.skill} is the most frequently requested skill, "
            f"appearing in {top_skill.count} of {total_jobs} job postings "
            f"({top_skill.percentage:.1f}%)."
        )
    else:
        demand_summary = "No recognized skills were found in the available job postings."

    market_insights = [
        f"The analysis covers {total_jobs} job postings.",
        f"The postings represent {len(companies)} unique companies.",
        (
            f"Salary information is available for "
            f"{salary_analysis.records_with_salary} of {total_jobs} postings "
            f"({salary_analysis.salary_disclosure_percentage:.1f}%)."
        ),
    ]

    if employer_demand:
        leaders = ", ".join(f"{item.company} ({item.count})" for item in employer_demand[:3])
        market_insights.append(f"Top hiring employers in this sample: {leaders}.")

    if skill_demand:
        market_insights.append(f"{len(skill_demand)} distinct skills were identified.")
    else:
        market_insights.append("No recognized skills were identified in the postings.")

    return MarketAnalysis(
        total_jobs=total_jobs,
        unique_companies=len(companies),
        salary_analysis=salary_analysis,
        top_skills=skill_demand,
        top_employers=employer_demand,
        demand_summary=demand_summary,
        market_insights=market_insights,
    )
