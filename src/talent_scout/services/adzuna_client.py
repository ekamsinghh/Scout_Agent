
import logging

import httpx

from talent_scout.config.settings import get_settings
from talent_scout.schemas.job import JobPosting
from talent_scout.schemas.search import JobSearchRequest

logger = logging.getLogger(__name__)


class AdzunaAPIError(Exception):
    pass


class AdzunaClient:
    def __init__(self, http_client: httpx.Client | None = None):
        settings = get_settings()

        if not settings.adzuna_app_id or not settings.adzuna_app_key:
            raise AdzunaAPIError(
                "Adzuna credentials are missing. Set ADZUNA_APP_ID and ADZUNA_APP_KEY."
            )

        self.app_id = settings.adzuna_app_id
        self.app_key = settings.adzuna_app_key
        self.base_url = settings.adzuna_base_url.rstrip("/")
        self.country = settings.adzuna_country.lower()
        self.http = http_client or httpx.Client(timeout=20.0)

    def search_jobs(
        self,
        request: JobSearchRequest,
        page: int = 1,
    ) -> list[JobPosting]:
        url = f"{self.base_url}/jobs/{self.country}/search/{page}"

        params = {
            "app_id": self.app_id,
            "app_key": self.app_key,
            "what": request.role,
            "where": request.location,
            "results_per_page": request.results_per_page,
            "max_days_old": request.date_posted,
            "content-type": "application/json",
        }

        if request.experience_level:
            params["what"] += f" {request.experience_level}"

        try:
            response = self.http.get(url, params=params)
            response.raise_for_status()
            payload = response.json()
        except httpx.HTTPError as exc:
            logger.exception("Adzuna API request failed")
            raise AdzunaAPIError(f"Adzuna request failed: {exc}") from exc
        except ValueError as exc:
            raise AdzunaAPIError("Adzuna returned invalid JSON") from exc

        if not isinstance(payload, dict):
            raise AdzunaAPIError("Unexpected Adzuna response format")

        results = payload.get("results", [])
        if not isinstance(results, list):
            raise AdzunaAPIError("Adzuna results field is invalid")

        return [self._normalize_job(item) for item in results]

    @staticmethod
    def _normalize_job(item: dict) -> JobPosting:
        company = item.get("company") or {}
        location = item.get("location") or {}

        return JobPosting(
            job_id=str(item.get("id", "")),
            title=item.get("title") or "Untitled",
            company=company.get("display_name"),
            location=location.get("display_name"),
            description=item.get("description"),
            salary_min=item.get("salary_min"),
            salary_max=item.get("salary_max"),
            currency=item.get("salary_currency"),
            created=item.get("created"),
            source="adzuna",
            redirect_url=item.get("redirect_url"),
        )
