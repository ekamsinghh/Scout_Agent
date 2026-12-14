
from talent_scout.analysis.skills import (
    analyze_skill_demand,
    extract_skills,
    extract_skills_from_jobs,
)
from talent_scout.schemas.job import JobPosting


def make_job(job_id, title="", description=""):
    return JobPosting(
        job_id=job_id,
        title=title,
        description=description,
    )


def test_extract_skills_from_description():
    job = make_job(
        "1",
        "Python Developer",
        "Experience with Django, AWS, Docker and PostgreSQL.",
    )

    skills = extract_skills(job)

    assert "python" in skills
    assert "django" in skills
    assert "aws" in skills
    assert "docker" in skills
    assert "postgresql" in skills


def test_normalize_skill_aliases():
    job = make_job(
        "1",
        "JS Developer",
        "Experience with ReactJS, NodeJS and K8s.",
    )

    skills = extract_skills(job)

    assert "javascript" in skills
    assert "react" in skills
    assert "node.js" in skills
    assert "kubernetes" in skills


def test_no_duplicate_skills():
    job = make_job(
        "1",
        "Python Developer",
        "Python, Python, Py and Python programming.",
    )

    skills = extract_skills(job)

    assert skills.count("python") == 1


def test_empty_description():
    job = make_job("1", "Python Developer", "")

    assert extract_skills(job) == ["python"]


def test_empty_job():
    job = make_job("1")

    assert extract_skills(job) == []


def test_extract_skills_from_multiple_jobs():
    jobs = [
        make_job("1", "Python Developer", "Python and Django"),
        make_job("2", "Java Developer", "Java and Spring Boot"),
    ]

    result = extract_skills_from_jobs(jobs)

    assert result[0].extracted_skills == ["django", "python"]
    assert "java" in result[1].extracted_skills
    assert "spring boot" in result[1].extracted_skills


def test_skill_demand_percentage():
    jobs = [
        make_job("1", "Python Developer", ""),
        make_job("2", "Python Developer", ""),
        make_job("3", "Java Developer", ""),
        make_job("4", "React Developer", ""),
    ]

    extract_skills_from_jobs(jobs)
    results = analyze_skill_demand(jobs)

    python = next(item for item in results if item.skill == "python")

    assert python.count == 2
    assert python.percentage == 50.0


def test_skill_demand_counts_each_skill_once_per_job():
    jobs = [
        make_job("1", "Python Developer", "Python and Py"),
        make_job("2", "Python Developer", "Python"),
    ]

    extract_skills_from_jobs(jobs)
    results = analyze_skill_demand(jobs)

    python = next(item for item in results if item.skill == "python")

    assert python.count == 2
    assert python.percentage == 100.0


def test_empty_skill_demand():
    assert analyze_skill_demand([]) == []


def test_top_n_limit():
    jobs = [
        make_job("1", "Python Java React Developer", ""),
    ]

    extract_skills_from_jobs(jobs)
    results = analyze_skill_demand(jobs, top_n=2)

    assert len(results) == 2


def test_deterministic_tie_ordering():
    jobs = [
        make_job("1", "Java Python Developer", ""),
    ]

    extract_skills_from_jobs(jobs)
    results = analyze_skill_demand(jobs)

    assert [item.skill for item in results] == ["java", "python"]
