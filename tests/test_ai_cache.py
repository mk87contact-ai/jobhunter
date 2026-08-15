import pytest
import sqlite3
from pathlib import Path
from db import init_db, get_ai_cache, set_ai_cache, _compute_cache_key

@pytest.fixture
def temp_db(tmp_path):
    db_path = tmp_path / "jobs.db"
    # Patch DB_PATH in db module
    import db
    db.DB_PATH = db_path
    init_db()
    return db_path

def test_ai_cache(temp_db):
    title, company, location, desc = "Job", "Comp", "Loc", "Desc"
    key = _compute_cache_key(title, company, location, desc)
    analysis = {
        "score": 80, "classification": "Good", "confidence": 90,
        "score_reason": "test", "ats_keywords": ["a"],
        "company_analysis": {"report": "r", "confidence": "high"},
        "key_factors": {"k": "v"}, "analysis_version": "1.7"
    }
    
    assert get_ai_cache(key) is None
    set_ai_cache(key, analysis)
    cached = get_ai_cache(key)
    assert cached is not None
    assert cached["score"] == 80
