import pytest
from scorer import analyze_job, fallback_analysis

def test_ai_fallback_persistence_prevention(monkeypatch):
    # Mock AI_PROVIDER to trigger fallback
    monkeypatch.setattr('scorer.AI_PROVIDER', 'gemini')
    
    # Run analysis
    result = analyze_job("Title", "Company", "Description")
    
    # Verify it is fallback and has is_fallback flag
    assert result.get("is_fallback") is True
    
    # The main.py logic (simulated check) would skip insert_job
    # Here we just verify the scorer's behavior
    assert result["classification"] == "Poor Fit"

def test_ai_success_persistence(monkeypatch):
    # Mock success path
    monkeypatch.setattr('scorer.AI_PROVIDER', 'groq')
    monkeypatch.setattr('scorer.GROQ_API_KEY', 'fake_key')
    
    # Need to mock the request
    import requests
    class MockResponse:
        status_code = 200
        def json(self):
            return {"choices": [{"message": {"content": '{"score": 80, "classification": "Strong Fit", "confidence": 90, "score_reason": "ok", "ats_keywords": [], "company_analysis": {"report": "ok", "confidence": "HIGH"}, "key_factors": {}}'}}]}
    
    monkeypatch.setattr(requests, 'post', lambda *args, **kwargs: MockResponse())
    
    result = analyze_job("Title", "Company", "Description")
    assert result.get("is_fallback") is False
    assert result["classification"] == "Strong Fit"
