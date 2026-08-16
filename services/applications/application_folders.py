import os
import json
import sqlite3
from pathlib import Path
from datetime import datetime

BASE_DIR = Path(__file__).resolve().parent
APPS_DIR = BASE_DIR / "applications"
DB_PATH = BASE_DIR / "jobs.db"

def _get_job_data(job_id):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute("SELECT * FROM jobs WHERE id = ?", (job_id,))
    job = c.fetchone()
    conn.close()
    return job

def ensure_application_folder(job_id, application_id):
    job = _get_job_data(job_id)
    folder_name = f"{job_id}_{application_id}"
    folder_path = APPS_DIR / folder_name
    
    if not folder_path.exists():
        folder_path.mkdir(parents=True)
        for sub in ["CV", "CoverLetters", "InterviewPrep", "Onboarding", "Correspondence"]:
            (folder_path / sub).mkdir()
            
        metadata = {
            "job_id": job_id,
            "application_id": application_id,
            "status": "New",
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat(),
            "company": job["company"] if job else "Unknown",
            "job_title": job["title"] if job else "Unknown",
            "documents": {
                "cv": [],
                "cover_letter": [],
                "interview_prep": [],
                "onboarding": [],
                "correspondence": []
            }
        }
        with open(folder_path / "metadata.json", "w") as f:
            json.dump(metadata, f, indent=4)
            
    return str(folder_path)

def get_application_folder(job_id, application_id):
    folder_path = APPS_DIR / f"{job_id}_{application_id}"
    return str(folder_path) if folder_path.exists() else None

def save_document(application_id, category, filename, content):
    # Znajdź folder aplikacji (zakładając strukturę)
    folder = next(APPS_DIR.glob(f"*_{application_id}"))
    category_map = {
        "CV": "CV",
        "CoverLetter": "CoverLetters",
        "InterviewPrep": "InterviewPrep",
        "Onboarding": "Onboarding",
        "Correspondence": "Correspondence"
    }
    
    sub_dir = folder / category_map.get(category, "Correspondence")
    file_path = sub_dir / filename
    
    with open(file_path, "wb") as f:
        f.write(content)
        
    # Aktualizacja metadanych
    meta_path = folder / "metadata.json"
    with open(meta_path, "r") as f:
        meta = json.load(f)
        
    meta["documents"][category.lower()].append(filename)
    meta["updated_at"] = datetime.now().isoformat()
    
    with open(meta_path, "w") as f:
        json.dump(meta, f, indent=4)
        
    return str(file_path)

def list_application_documents(application_id):
    folder = next(APPS_DIR.glob(f"*_{application_id}"))
    meta_path = folder / "metadata.json"
    with open(meta_path, "r") as f:
        meta = json.load(f)
    return meta["documents"]
