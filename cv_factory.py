import bootstrap_paths  # noqa: F401 (dodaje ścieżki do przeniesionych modułów)
import db
import json
import content_library
import logging
from datetime import datetime
from config import CANDIDATE_PROFILE

logger = logging.getLogger("jobhunter.cv_factory")

def _calculate_ats_score(cv_content: dict, job_keywords: list) -> float:
    """Oblicza pokrycie słów kluczowych ATS."""
    if not job_keywords:
        return 100.0
        
    text = json.dumps(cv_content).lower()
    matches = [kw for kw in job_keywords if kw.lower() in text]
    return (len(matches) / len(job_keywords)) * 100.0

def _calculate_readability(cv_content: dict) -> float:
    """Prosty heurystyk czytelności."""
    score = 0.0
    sections = cv_content.get("sections", {})
    
    # Punkty za obecność kluczowych sekcji
    important_sections = ["headline", "summary", "experience", "skills", "education"]
    for section in important_sections:
        if sections.get(section):
            score += 15.0
            
    # Punkty za bullets w doświadczeniu
    exp = sections.get("experience", [])
    if exp and any(isinstance(e, dict) and e.get("bullets") for e in exp):
        score += 25.0
        
    return min(score, 100.0)

def generate_cv(job_id: int, profile_id: int = None, persona: str = "GLOBAL") -> dict:
    """Generuje draft CV."""
    # 1. Pobierz ofertę
    job = db.get_job(job_id)
    if not job:
        return {}
        
    ats_keywords = json.loads(job.get("ats_keywords", "[]"))
    
    # 2. Pobierz profil
    profile = None
    if profile_id:
        profile = db.fetch_one("SELECT * FROM master_career_profile WHERE id = ?", (profile_id,))
        if profile:
            # Parse JSON fields
            for field in ["target_roles", "skills", "achievements", "projects"]:
                profile[field] = json.loads(profile.get(field, "[]"))
                
    if not profile:
        profile = {
            "profile_name": "DEFAULT",
            "headline": "Specjalista",
            "summary": "Doświadczony profesjonalista.",
            "skills": CANDIDATE_PROFILE.get("skills", []),
            "experience": CANDIDATE_PROFILE.get("experience", []),
            "education": "Wyższe",
            "certifications": ", ".join(CANDIDATE_PROFILE.get("certifications", [])),
            "languages": ", ".join([f"{k} ({v})" for k, v in CANDIDATE_PROFILE.get("languages", {}).items()])
        }
        
    # 3. Wybór treści z content_library
    relevant_content = content_library.search_content(ats_keywords)
    
    # 4. Budowanie sekcji CV
    cv_sections = {
        "headline": profile.get("headline"),
        "summary": profile.get("summary"),
        "experience": [],
        "achievements": [],
        "projects": [],
        "skills": profile.get("skills", []),
        "education": profile.get("education"),
        "certifications": profile.get("certifications"),
        "languages": profile.get("languages")
    }
    
    # Grupowanie treści z biblioteki do odpowiednich sekcji
    for item in relevant_content:
        content_type = item.get("content_type")
        content_data = {
            "content_id": item.get("content_id"),
            "title": item.get("title"),
            "description": item.get("description"),
            "bullets": item.get("bullets")
        }
        if content_type == "experience":
            cv_sections["experience"].append(content_data)
        elif content_type == "achievement":
            cv_sections["achievements"].append(content_data)
        elif content_type == "project":
            cv_sections["projects"].append(content_data)
            
    # Jeśli biblioteka jest pusta, użyj danych z profilu jako fallback
    if not cv_sections["experience"] and "experience" in profile:
        cv_sections["experience"] = profile["experience"]

    cv_data = {
        "cv_id": f"CV-{datetime.now().strftime('%Y%m%d-%H%M%S')}",
        "job_id": job_id,
        "profile_id": profile_id,
        "persona": persona,
        "sections": cv_sections,
        "ats_keywords": ats_keywords
    }
    
    # 5. Obliczanie punktacji
    ats_score = _calculate_ats_score(cv_data, ats_keywords)
    readability = _calculate_readability(cv_data)
    
    cv_data["score"] = (ats_score + readability) / 2
    cv_data["quality_checks"] = {
        "ats_score": ats_score,
        "readability": readability,
        "missing_keywords": [kw for kw in ats_keywords if kw.lower() not in json.dumps(cv_data).lower()]
    }
    
    # 6. Zapis do cv_versions
    query = '''INSERT INTO cv_versions 
               (cv_id, job_id, profile_id, persona, version_number, content_json, ats_score, readability_score, status, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)'''
    
    # Pobierz najwyższy numer wersji dla tej oferty
    v_row = db.fetch_one("SELECT MAX(version_number) as max_v FROM cv_versions WHERE job_id = ?", (job_id,))
    next_version = (v_row['max_v'] or 0) + 1 if v_row else 1
    
    params = (
        cv_data["cv_id"], job_id, profile_id, persona, next_version,
        json.dumps(cv_data["sections"]), ats_score, readability, "DRAFT", datetime.now().isoformat()
    )
    
    success = db.execute_query(query, params)
    if not success:
        logger.error(f"Nie udało się zapisać CV do bazy dla job_id={job_id}")
        return {}
    
    # Inkrementacja użycia treści
    for item in relevant_content:
        content_library.increment_usage(item["content_id"])
        
    return cv_data
