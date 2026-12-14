
from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    openai_api_key: str = ""
    openai_model: str = "gpt-4.1-mini"

    adzuna_app_id: str = ""
    adzuna_app_key: str = ""
    adzuna_country: str = "in"

    report_output_dir: str = "reports"
    
    min_job_results: int = 10
    max_search_retries: int = 2
    max_batch_concurrency: int = 5
    
    log_level: str = "INFO"

    adzuna_base_url: str = "https://api.adzuna.com/v1/api"


@lru_cache
def get_settings() -> Settings:
    return Settings()
