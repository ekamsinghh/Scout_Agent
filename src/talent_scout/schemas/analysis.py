from pydantic import BaseModel, Field


class SalaryAnalysis(BaseModel):
    sample_size: int = 0
    records_with_salary: int = 0
    salary_disclosure_percentage: float = 0.0
    minimum: float | None = None
    maximum: float | None = None
    average: float | None = None
    median: float | None = None
    middle_50_minimum: float | None = None
    middle_50_maximum: float | None = None
    currency: str | None = None


class SkillDemand(BaseModel):
    skill: str
    count: int
    percentage: float


class EmployerDemand(BaseModel):
    company: str
    count: int


class MarketAnalysis(BaseModel):
    total_jobs: int
    unique_companies: int
    salary_analysis: SalaryAnalysis
    top_skills: list[SkillDemand] = Field(default_factory=list)
    top_employers: list[EmployerDemand] = Field(default_factory=list)
    demand_summary: str = ""
    market_insights: list[str] = Field(default_factory=list)


class MarketNarrative(BaseModel):
    demand_summary: str
    market_insights: list[str] = Field(default_factory=list)
