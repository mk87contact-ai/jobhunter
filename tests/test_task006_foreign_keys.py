import pytest
import sqlite3
import os
import db
from pathlib import Path

# Setup temporary DB for testing FK constraints
TEST_DB = "/tmp/test_task006.db"
ORIGINAL_DB_PATH = db.DB_PATH

def setup_function():
    db.DB_PATH = TEST_DB
    if os.path.exists(TEST_DB):
        os.remove(TEST_DB)
    conn = sqlite3.connect(TEST_DB)
    conn.execute("PRAGMA foreign_keys = ON;")
    c = conn.cursor()
    c.execute('''CREATE TABLE jobs (id INTEGER PRIMARY KEY)''')
    c.execute('''CREATE TABLE applications (
        id INTEGER PRIMARY KEY,
        job_id INTEGER,
        FOREIGN KEY(job_id) REFERENCES jobs(id)
    )''')
    conn.commit()
    conn.close()

def teardown_function():
    db.DB_PATH = ORIGINAL_DB_PATH

def test_foreign_key_constraint_enforced():
    conn = db._get_db_connection()
    c = conn.cursor()
    
    # Próba wstawienia aplikacji z nieistniejącym job_id
    with pytest.raises(sqlite3.IntegrityError):
        c.execute("INSERT INTO applications (job_id) VALUES (999)")
        conn.commit()
    conn.close()

def test_foreign_key_valid_insert():
    conn = db._get_db_connection()
    c = conn.cursor()
    c.execute("INSERT INTO jobs (id) VALUES (1)")
    c.execute("INSERT INTO applications (job_id) VALUES (1)")
    conn.commit()
    conn.close()
    
    # Weryfikacja
    conn = db._get_db_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM applications WHERE job_id=1")
    assert c.fetchone() is not None
    conn.close()
