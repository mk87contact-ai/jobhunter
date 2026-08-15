import pytest
import sqlite3
import json
import os
from pathlib import Path
from unittest.mock import patch, MagicMock
import db
import application_workflow
import application_folders

# Setup database and other things for testing
@pytest.fixture
def setup_db(tmp_path):
    db_path = tmp_path / "jobs.db"
    
    # Configure db.DB_PATH to use temporary DB
    with patch("db.DB_PATH", db_path):
        conn = sqlite3.connect(db_path)
        conn.execute("CREATE TABLE jobs (id INTEGER PRIMARY KEY, title TEXT, company TEXT)")
        conn.execute("CREATE TABLE applications (id INTEGER PRIMARY KEY, job_id INTEGER, status TEXT, updated_at TEXT)")
        conn.execute("INSERT INTO jobs VALUES (1, 'Software Engineer', 'Company A')")
        conn.execute("INSERT INTO applications VALUES (1, 1, 'DISCOVERED', '2023-01-01')")
        conn.commit()
        conn.close()
        yield db_path

@pytest.fixture
def setup_apps_dir(tmp_path):
    apps_dir = tmp_path / "applications"
    apps_dir.mkdir()
    # Configure application_folders.APPS_DIR to use temporary apps dir
    with patch("application_folders.APPS_DIR", apps_dir):
        yield apps_dir

def test_update_application_status_success(setup_db, setup_apps_dir):
    with patch("db.DB_PATH", setup_db):
        with patch("application_folders.APPS_DIR", setup_apps_dir):
            result = application_workflow.update_application_status(1, "SCREENING")
            assert result["success"] is True
            
            # Check DB
            app = db.fetch_one("SELECT status FROM applications WHERE id=1")
            assert app["status"] == "SCREENING"
            
            # Check Folder
            folder = setup_apps_dir / "1_1"
            assert folder.exists()
            assert (folder / "metadata.json").exists()
            with open(folder / "metadata.json", "r") as f:
                meta = json.load(f)
                assert meta["status"] == "SCREENING"


@patch("notifications.send_followup_reminder")
@patch("cv_tailoring.save_tailored_documents")
def test_update_application_sent_calls_tailoring(mock_tailoring, mock_reminder, setup_db, setup_apps_dir):
    with patch("db.DB_PATH", setup_db):
        with patch("application_folders.APPS_DIR", setup_apps_dir):
            # Dodaj wymagane dane do bazy dla tailoring
            conn = sqlite3.connect(setup_db)
            conn.execute("CREATE TABLE IF NOT EXISTS cv_versions (job_id INTEGER, profile_id INTEGER)")
            conn.execute("INSERT INTO cv_versions VALUES (1, 100)")
            conn.commit()
            conn.close()
            
            application_workflow.update_application_status(1, "APPLICATION_SENT")
            
            mock_tailoring.assert_called_once_with(1, 1, 100)
            mock_reminder.assert_called_once_with(1)


def test_update_screening_creates_interview_prep(setup_db, setup_apps_dir):
    with patch("db.DB_PATH", setup_db):
        with patch("application_folders.APPS_DIR", setup_apps_dir):
            application_workflow.update_application_status(1, "SCREENING")
            folder = setup_apps_dir / "1_1"
            assert (folder / "InterviewPrep" / "InterviewPrep.md").exists()

def test_update_offer_creates_onboarding(setup_db, setup_apps_dir):
    with patch("db.DB_PATH", setup_db):
        with patch("application_folders.APPS_DIR", setup_apps_dir):
            application_workflow.update_application_status(1, "OFFER")
            folder = setup_apps_dir / "1_1"
            assert (folder / "Onboarding" / "Onboarding.md").exists()
