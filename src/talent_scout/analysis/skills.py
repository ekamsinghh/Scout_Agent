
import re
from collections import Counter

from talent_scout.schemas.analysis import SkillDemand
from talent_scout.schemas.job import JobPosting


# Canonical skill names and their common variations.
SKILL_ALIASES = {
    "python": ["python", "py"],
    "java": ["java"],
    "javascript": ["javascript", "js"],
    "typescript": ["typescript", "ts"],
    "react": ["react", "react.js", "reactjs"],
    "angular": ["angular", "angularjs"],
    "node.js": ["node.js", "nodejs", "node js"],
    "django": ["django"],
    "flask": ["flask"],
    "fastapi": ["fastapi", "fast api"],
    "sql": ["sql"],
    "mysql": ["mysql"],
    "postgresql": ["postgresql", "postgres"],
    "mongodb": ["mongodb", "mongo db"],
    "aws": ["aws", "amazon web services"],
    "azure": ["azure", "microsoft azure"],
    "gcp": ["gcp", "google cloud platform"],
    "docker": ["docker"],
    "kubernetes": ["kubernetes", "k8s"],
    "git": ["git"],
    "linux": ["linux"],
    "machine learning": ["machine learning", "ml"],
    "deep learning": ["deep learning"],
    "artificial intelligence": ["artificial intelligence", "ai"],
    "pandas": ["pandas"],
    "numpy": ["numpy"],
    "tensorflow": ["tensorflow"],
    "pytorch": ["pytorch"],
    "power bi": ["power bi", "powerbi"],
    "tableau": ["tableau"],
    "excel": ["excel", "microsoft excel"],
    "c++": ["c++"],
    "c#": ["c#"],
    "go": ["golang"],
    "rust": ["rust"],
    "spring boot": ["spring boot"],
    "graphql": ["graphql"],
    "rest api": ["rest api", "restful api"],
}


def extract_skills(job: JobPosting) -> list[str]:
    """Extract recognized skills from a job title and description."""

    text = f"{job.title or ''} {job.description or ''}".lower()

    extracted = set()

    for canonical_skill, aliases in SKILL_ALIASES.items():
        for alias in aliases:
            pattern = rf"(?<![a-z0-9]){re.escape(alias)}(?![a-z0-9])"

            if re.search(pattern, text):
                extracted.add(canonical_skill)
                break

    return sorted(extracted)


def extract_skills_from_jobs(
    jobs: list[JobPosting],
) -> list[JobPosting]:
    """Populate extracted_skills for every job."""

    for job in jobs:
        job.extracted_skills = extract_skills(job)

    return jobs


def analyze_skill_demand(
    jobs: list[JobPosting],
    top_n: int = 20,
) -> list[SkillDemand]:
    """Calculate skill frequency and demand percentage."""

    if not jobs:
        return []

    counts = Counter()

    for job in jobs:
        # Count each skill at most once per job.
        counts.update(set(job.extracted_skills))

    total_jobs = len(jobs)

    results = [
        SkillDemand(
            skill=skill,
            count=count,
            percentage=round((count / total_jobs) * 100, 2),
        )
        for skill, count in counts.items()
    ]

    results.sort(key=lambda item: (-item.count, item.skill))

    return results[:max(0, top_n)]
