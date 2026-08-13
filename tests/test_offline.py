"""
Testy jednostkowe dla krytycznych funkcji (bez potrzeby API).
Uruchom: python3 -m pytest tests/test_offline.py -v
"""
import sys
import os
import time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from db import _normalize_url, _compute_hash
from validator import validate_analysis, fallback_analysis, classify_score


def test_normalize_url_removes_utm():
    url = "https://example.com/job?utm_source=fb&id=123"
    result = _normalize_url(url)
    assert "utm_source" not in result
    assert "id=123" in result


def test_normalize_url_preserves_path():
    url = "https://example.com/path/to/job"
    result = _normalize_url(url)
    assert result == url


def test_compute_hash_is_stable():
    h1 = _compute_hash("PM", "Firma", "Warszawa", "opis stanowiska")
    h2 = _compute_hash("PM", "Firma", "Warszawa", "opis stanowiska")
    assert h1 == h2


def test_compute_hash_differs_for_diff_content():
    h1 = _compute_hash("PM", "Firma", "Warszawa", "opis A")
    h2 = _compute_hash("PM", "Firma", "Warszawa", "opis B")
    assert h1 != h2


def test_classify_score():
    assert classify_score(90) == "Strong Fit"
    assert classify_score(75) == "Good Fit"
    assert classify_score(60) == "Weak Fit"
    assert classify_score(30) == "Poor Fit"


def test_validate_correct_data():
    data = {
        "score": 85,
        "classification": "Strong Fit",
        "confidence": 90,
        "score_reason": "Dobrze pasuje",
        "ats_keywords": ["USG", "B2B"],
        "company_analysis": {"report": "OK", "confidence": "HIGH"},
        "key_factors": {}
    }
    ok, result = validate_analysis(data)
    assert ok
    assert result["classification"] == "Strong Fit"


def test_validate_missing_key():
    data = {"score": 50}
    ok, result = validate_analysis(data)
    assert not ok
    assert result["classification"] == "Poor Fit"


def test_fallback_analysis():
    fb = fallback_analysis("test")
    assert fb["score"] == 0
    assert fb["classification"] == "Poor Fit"
    assert fb["confidence"] == 0


from rate_limiter import GroqRateLimiter

def test_rate_limiter_waits():
    limiter = GroqRateLimiter(rpm_limit=10)
    start = time.time()
    limiter.wait_if_needed()
    first_done = time.time()
    limiter.wait_if_needed()
    second_done = time.time()

    assert first_done - start < 0.1  # pierwsze wywołanie nie czeka
    assert second_done - first_done >= 5.9  # drugie czeka ~6 sekund

print("✅ Wszystkie testy offline przeszły pomyślnie!")
