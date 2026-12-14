
from pydantic import BaseModel, Field


class JobSearchRequest(BaseModel):
    role: str = Field(min_length=2, description="Target job title or role")
    location: str = Field(min_length=2, description="Target city, region, or country")
    experience_level: str | None = None
    date_posted: str = "30"
    results_per_page: int = Field(default=50, ge=1, le=100)
