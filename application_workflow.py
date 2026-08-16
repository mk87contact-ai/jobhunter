import bootstrap_paths  # noqa: F401 (dodaje ścieżki do przeniesionych modułów)
import json
import os
from datetime import datetime
from pathlib import Path
import db
import application_folders
import notifications
import cv_tailoring

def update_application_status(application_id: int, new_status: str) -> dict:
    # 1. Pobierz job_id
    app = db.fetch_one("SELECT job_id FROM applications WHERE id=?", (application_id,))
    if not app:
        return {"success": False, "error": "Application not found"}
    job_id = app["job_id"]

    # 2. Aktualizuj status w bazie
    updated = db.execute_query(
        "UPDATE applications SET status=?, updated_at=? WHERE id=?",
        (new_status, datetime.now().isoformat(), application_id)
    )
    if not updated:
        return {"success": False, "error": "Failed to update status in DB"}

    # 3. Zapewnij folder aplikacji
    folder_path = application_folders.ensure_application_folder(job_id, application_id)
    folder = Path(folder_path)

    # 4. Obsługa statusów
    if new_status == "APPLICATION_SENT":
        # Pobierz profile_id (dla uproszczenia bierzemy pierwszy dopasowany)
        cv_version = db.fetch_one("SELECT profile_id FROM cv_versions WHERE job_id=?", (job_id,))
        if cv_version:
            profile_id = cv_version["profile_id"]
            cv_tailoring.save_tailored_documents(job_id, application_id, profile_id)
            
        # Follow-up
        notifications.send_followup_reminder(application_id)
        
    elif new_status == "SCREENING":
        # Utwórz InterviewPrep.md
        interview_prep_path = folder / "InterviewPrep" / "InterviewPrep.md"
        if not interview_prep_path.exists():
            with open(interview_prep_path, "w") as f:
                f.write(f"# Interview Preparation\n\nCompany: ...\nPosition: ...\n\nQuestions:\n- ...\n\nNotes:\n- ...\n")
    
    elif new_status == "OFFER":
        # Utwórz Onboarding.md
        onboarding_path = folder / "Onboarding" / "Onboarding.md"
        if not onboarding_path.exists():
            with open(onboarding_path, "w") as f:
                f.write(f"# Onboarding\n\nFirst days:\n- ...\n\nDocuments:\n- ...\n\nChecklist:\n- ...\n")

    # 5. Aktualizacja metadata.json
    meta_path = folder / "metadata.json"
    with open(meta_path, "r") as f:
        meta = json.load(f)
    
    meta["status"] = new_status
    meta["updated_at"] = datetime.now().isoformat()
    
    with open(meta_path, "w") as f:
        json.dump(meta, f, indent=4)
        
    return {"success": True}
