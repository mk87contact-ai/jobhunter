import pytest
import sqlite3
from unittest.mock import patch
import cv_factory
import db

def test_generate_cv_db_failure_returns_empty():
    # Setup: Wymuszenie błędu w bazie przez mockowanie db.execute_query, żeby zwracał False
    with patch("db.get_job", return_value={"id": 1, "ats_keywords": "[]"}), \
         patch("db.fetch_one", return_value=None), \
         patch("db.execute_query", return_value=False):
        # job_id=1, profile_id=1
        cv = cv_factory.generate_cv(job_id=1, profile_id=1)
        assert cv == {}
