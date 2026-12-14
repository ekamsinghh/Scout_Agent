from pydantic import BaseModel, Field


class SalaryAnalysis(BaseModel):
    sample_size: int = 0
    records_with_salary: int = 0
    minimum: float | None = None
    maximum: float | None = None
    average: float | None = None
    median: float | None = None
    currency: str | None = None


class SkillDemand(BaseModel):
    skill: str
    count: int
    percentage: float


class MarketAnalysis(BaseModel):
    total_jobs: int
    unique_companies: int
    salary_analysis: SalaryAnalysis
    top_skills: list[SkillDemand] = Field(default_factory=list)
    demand_summary: str = ""
    market_insights: list[str] = Field(default_factory=list)


class MarketNarrative(BaseModel):
    demand_summary: str
    market_insights: list[str] = Field(default_factory=list)
