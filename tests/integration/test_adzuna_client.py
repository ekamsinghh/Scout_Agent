
import httpx
import pytest

from talent_scout.config.settings import get_settings
from talent_scout.schemas.search import JobSearchRequest
from talent_scout.services.adzuna_client import AdzunaAPIError, AdzunaClient


@pytest.fixture
def mock_response():
    return {
        "results": [
            {
                "id": "12345",
                "title": "Python Developer",
                "company": {"display_name": "Example Ltd"},
                "location": {"display_name": "Bengaluru"},
                "description": "Python and FastAPI development",
                "salary_min": 800000,
                "salary_max": 1200000,
                "salary_currency": "INR",
                "created": "2026-12-01T10:00:00Z",
                "redirect_url": "https://example.com/job/12345",
            }
        ]
    }


def test_search_jobs_normalizes_response(monkeypatch, mock_response):
    monkeypatch.setenv("ADZUNA_APP_ID", "test-id")
    monkeypatch.setenv("ADZUNA_APP_KEY", "test-key")
    get_settings.cache_clear()

    def handler(request):
        assert "/jobs/in/search/1" in str(request.url)
        return httpx.Response(200, json=mock_response)

    http_client = httpx.Client(transport=httpx.MockTransport(handler))
    client = AdzunaClient(http_client=http_client)

    jobs = client.search_jobs(
        JobSearchRequest(role="Python Developer", location="Bengaluru")
    )

    assert len(jobs) == 1
    assert jobs[0].job_id == "12345"
    assert jobs[0].company == "Example Ltd"
    assert jobs[0].salary_min == 800000
    assert jobs[0].currency == "INR"

    http_client.close()
    get_settings.cache_clear()

def test_missing_credentials_raises_error(monkeypatch):
    monkeypatch.setenv("ADZUNA_APP_ID", "")
    monkeypatch.setenv("ADZUNA_APP_KEY", "")
    get_settings.cache_clear()

    with pytest.raises(AdzunaAPIError, match="credentials are missing"):
        AdzunaClient()

    get_settings.cache_clear()

def test_api_failure_raises_error(monkeypatch):
    monkeypatch.setenv("ADZUNA_APP_ID", "test-id")
    monkeypatch.setenv("ADZUNA_APP_KEY", "test-key")
    get_settings.cache_clear()

    def handler(request):
        return httpx.Response(500)

    http_client = httpx.Client(transport=httpx.MockTransport(handler))
    client = AdzunaClient(http_client=http_client)

    with pytest.raises(AdzunaAPIError, match="Adzuna request failed"):
        client.search_jobs(
            JobSearchRequest(role="Python Developer", location="Bengaluru")
        )

    http_client.close()
    get_settings.cache_clear()
