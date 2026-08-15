import pytest
from unittest.mock import patch, MagicMock
from fetchers import fetch_serpapi

# Mock danych
MOCK_JOBS = {
    "jobs_results": [
        {
            "title": "Software Engineer B2B",
            "company_name": "Tech Corp",
            "location": "Remote",
            "description": "Great job B2B",
            "job_id": "123",
            "detected_extensions": {"posted_at": "2026-08-15"}
        }
    ]
}

def test_fetch_serpapi_success():
    with patch("serpapi.Client") as mock_client:
        mock_instance = mock_client.return_value
        mock_search = mock_instance.search.return_value
        mock_search.as_dict.return_value = MOCK_JOBS
        
        with patch("config.SERPAPI_ENABLED", True), patch("config.SERPAPI_API_KEY", "key"):
            results = fetch_serpapi()
            assert len(results) == 1
            assert results[0]["title"] == "Software Engineer B2B"
            assert results[0]["source"] == "serpapi"

def test_fetch_serpapi_disabled():
    with patch("config.SERPAPI_ENABLED", False):
        results = fetch_serpapi()
        assert results == []

def test_fetch_serpapi_missing_key():
    with patch("config.SERPAPI_ENABLED", True), patch("config.SERPAPI_API_KEY", None):
        results = fetch_serpapi()
        assert results == []

def test_fetch_serpapi_api_error():
    with patch("serpapi.Client") as mock_client:
        mock_instance = mock_client.return_value
        mock_search = mock_instance.search.return_value
        mock_search.as_dict.return_value = {"error": "Invalid API Key"}
        
        with patch("config.SERPAPI_ENABLED", True), patch("config.SERPAPI_API_KEY", "key"):
            results = fetch_serpapi()
            assert results == []

def test_fetch_serpapi_malformed():
    with patch("serpapi.Client") as mock_client:
        mock_instance = mock_client.return_value
        mock_search = mock_instance.search.return_value
        mock_search.as_dict.return_value = {"something": "else"}
        
        with patch("config.SERPAPI_ENABLED", True), patch("config.SERPAPI_API_KEY", "key"):
            results = fetch_serpapi()
            assert results == []
