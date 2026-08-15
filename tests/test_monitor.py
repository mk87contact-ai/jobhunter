import pytest
import sqlite3
from unittest.mock import patch
from datetime import datetime
from monitor import count_groq_analyses_today, count_adzuna_requests_today, count_serpapi_searches_this_month, check_limits

@pytest.fixture
def mock_db(tmp_path):
    db_path = tmp_path / "jobs.db"
    conn = sqlite3.connect(db_path)
    conn.execute('''CREATE TABLE usage_log (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        service TEXT,
        action TEXT,
        created_at TEXT
    )''')
    conn.commit()
    conn.close()
    
    # Patch db module to use temp db
    import db
    db.DB_PATH = db_path
    
    return db_path

def test_count_groq(mock_db):
    from db import log_usage
    log_usage('groq', 'analyze')
    assert count_groq_analyses_today() == 1

def test_count_adzuna(mock_db):
    from db import log_usage
    log_usage('adzuna', 'request')
    assert count_adzuna_requests_today() == 1

def test_check_limits(mock_db):
    from db import log_usage
    # OK
    assert check_limits()["status"] == "OK"
    
    # Warning
    for _ in range(30):
        log_usage('groq', 'analyze')
    
    # Thresholds are 300, 30, 200.
    # 0.8 thresholds are 240, 24, 160.
    # I need to add more logs to trigger warning.
    
    # Let's mock thresholds in config to be smaller for easier testing
    # Thresholds: 300, 30, 200. WARNING: 240, 24, 160.
    # To get WARNING for Groq, I need groq between 240 and 300.
    # If I mock GROQ_DAILY to 100, WARNING is 80.
    
    with patch('monitor.ALERT_THRESHOLD_GROQ_DAILY', 100):
        # Add 80 logs
        for _ in range(50): # Total 80
            log_usage('groq', 'analyze')
        assert check_limits()["status"] == "WARNING" 
    
    # Trigger CRITICAL
    with patch('monitor.ALERT_THRESHOLD_GROQ_DAILY', 100):
        for _ in range(20): # Total 100
            log_usage('groq', 'analyze')
        assert check_limits()["status"] == "CRITICAL"
