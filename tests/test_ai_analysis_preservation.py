import sqlite3
import pytest
import sys
import os

# Ensure DB_PATH points to a temporary test DB
TEST_DB = "/tmp/test_ai_preservation.db"

def setup_module():
    # Setup temp DB
    conn = sqlite3.connect(TEST_DB)
    c = conn.cursor()
    c.execute('''CREATE TABLE jobs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT, company TEXT, location TEXT, description TEXT, url TEXT,
        normalized_url TEXT, date_added TEXT, content_hash TEXT,
        score INTEGER, classification TEXT, confidence INTEGER,
        score_reason TEXT, ats_keywords TEXT, created_at TEXT
    )''')
    # Insert initial offer with AI fields
    c.execute('''INSERT INTO jobs 
        (title, company, score, classification, confidence, ats_keywords) 
        VALUES (?, ?, ?, ?, ?, ?)''', 
        ('Job Title', 'Company', 85, 'Strong Fit', 90, '["key1"]'))
    conn.commit()
    conn.close()

def teardown_module():
    if os.path.exists(TEST_DB):
        os.remove(TEST_DB)

def test_ai_analysis_preservation():
    # Mock db.DB_PATH for the test run
    import db
    db.DB_PATH = TEST_DB
    
    # Verify initial state
    conn = sqlite3.connect(TEST_DB)
    c = conn.cursor()
    c.execute("SELECT score, classification FROM jobs WHERE id=1")
    row = c.fetchone()
    assert row[0] == 85
    assert row[1] == 'Strong Fit'
    
    # Perform refresh_job_raw
    from db import refresh_job_raw
    raw_data = {'title': 'New Title', 'company': 'New Company', 'url': 'http://new.url', 'description': 'desc'}
    refresh_job_raw(1, raw_data)
    
    # Verify AI fields preserved, source fields updated
    c.execute("SELECT title, score, classification FROM jobs WHERE id=1")
    row = c.fetchone()
    assert row[0] == 'New Title'
    assert row[1] == 85  # Preserved
    assert row[2] == 'Strong Fit' # Preserved
    conn.close()
