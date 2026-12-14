from pydantic import BaseModel, Field


class JobPosting(BaseModel):
    job_id: str
    title: str
    company: str | None = None
    location: str | None = None
    description: str | None = None
    salary_min: float | None = None
    salary_max: float | None = None
    currency: str | None = None
    created: str | None = None
    source: str = "adzuna"
    redirect_url: str | None = None
    extracted_skills: list[str] = Field(default_factory=list)
    salary_period: str = "annual"
