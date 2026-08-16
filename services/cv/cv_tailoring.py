import json
import re
from datetime import datetime
from db import get_job, fetch_one
from application_folders import save_document

def _clean_text(text: str) -> str:
    """Oczyszcza tekst z potencjalnych problemów z kodowaniem."""
    if not text:
        return "[BRAK DANYCH]"
    # Normalizacja znaków Unicode może pomóc w usunięciu niektórych artefaktów
    return text.encode('utf-8', 'ignore').decode('utf-8')

def generate_gap_report(job_id: int, profile_id: int) -> list[str]:
    """
    Zwraca listę luk na podstawie macierzy dopasowania.
    Przykład: 'Brak umiejętności X – rozważ kurs Y'.
    """
    matches = match_profile_to_job(profile_id, job_id)
    gaps = []
    for match in matches:
        if match['confidence'] == 'BRAK':
            gaps.append(f"Brak umiejętności/wymagania '{match['requirement']}'")
    return gaps

def save_tailored_documents(job_id: int, application_id: int, profile_id: int) -> dict:
    """
    Zapisuje CV i list do folderu aplikacji przez application_folders.py.
    Aktualizuje metadata.json.
    Zwraca ścieżki zapisanych plików.
    """
    cv_content = generate_tailored_cv(job_id, profile_id)
    cl_content = generate_cover_letter(job_id, profile_id)
    
    cv_path = save_document(application_id, "CV", "tailored_cv.md", cv_content.encode('utf-8'))
    cl_path = save_document(application_id, "CoverLetter", "cover_letter.md", cl_content.encode('utf-8'))
    
    return {"cv": cv_path, "cover_letter": cl_path}

def generate_tailored_cv(job_id: int, profile_id: int, template_name: str = "GLOBAL") -> str:
    """
    Generuje CV w Markdown na podstawie profilu i oferty.
    """
    job = get_job(job_id)
    profile = fetch_one("SELECT * FROM master_career_profile WHERE id=?", (profile_id,))
    
    if not job or not profile:
        return "# Błąd: Nie znaleziono danych oferty lub profilu."

    matches = match_profile_to_job(profile_id, job_id)
    
    # Budowa Markdown
    cv = []
    cv.append(f"# {_clean_text(profile.get('profile_name', '[BRAK DANYCH]'))}")
    cv.append(f"## {_clean_text(profile.get('headline', '[BRAK DANYCH]'))}")
    
    cv.append("## Podsumowanie zawodowe")
    cv.append(_clean_text(profile.get('summary', '[BRAK DANYCH]')) + "\n")
    
    cv.append("## Doświadczenie zawodowe")
    cv.append(_clean_text(profile.get('achievements', '[BRAK DANYCH]')) + "\n")
    
    cv.append("## Umiejętności")
    # Priorytetyzacja umiejętności na podstawie dopasowań
    matched_skills = [m['requirement'] for m in matches if m['candidate_match']]
    other_skills = [s.strip() for s in _clean_text(profile.get('skills', '')).split(',') if s.strip()]
    
    seen_skills = set()
    for skill in matched_skills:
        skill_clean = _clean_text(skill)
        if skill_clean not in seen_skills:
            cv.append(f"- **{skill_clean}**")
            seen_skills.add(skill_clean)
    for skill in other_skills:
        skill_clean = _clean_text(skill)
        if skill_clean not in seen_skills:
            cv.append(f"- {skill_clean}")
            seen_skills.add(skill_clean)
    cv.append("")
    
    cv.append("## Wykształcenie")
    cv.append(_clean_text(profile.get('education', '[BRAK DANYCH]')) + "\n")
    
    cv.append("## Certyfikaty")
    cv.append(_clean_text(profile.get('certifications', '[BRAK DANYCH]')))
    
    return "\n".join(cv)

def generate_cover_letter(job_id: int, profile_id: int) -> str:
    """
    Generuje list motywacyjny w Markdown.
    """
    job = get_job(job_id)
    profile = fetch_one("SELECT * FROM master_career_profile WHERE id=?", (profile_id,))
    
    if not job or not profile:
        return "Błąd: Nie znaleziono danych."

    matches = match_profile_to_job(profile_id, job_id)
    # Wybieramy tylko silne dopasowania
    strong_matches = [m['requirement'] for m in matches if m['confidence'] == 'SILNY'][:3]
    
    cl = []
    cl.append(f"Szanowni Państwo,")
    cl.append(f"W odpowiedzi na ofertę pracy na stanowisko {_clean_text(job.get('title'))} w firmie {_clean_text(job.get('company'))}, przesyłam swoją aplikację.")
    
    if strong_matches:
        cl.append(f"\nMoje doświadczenie obejmuje kluczowe wymagania oferty, w tym: {', '.join([_clean_text(m) for m in strong_matches])}.")
    
    cl.append(f"\nBędę wdzięczny za możliwość przedstawienia mojej kandydatury podczas rozmowy.")
    cl.append(f"\nZ poważaniem,")
    cl.append(f"{_clean_text(profile.get('profile_name', '[BRAK DANYCH]'))}")
    
    return "\n".join(cl)

def analyze_job_requirements(job_id: int) -> dict:
    """
    Pobiera ofertę z tabeli jobs i zwraca słownik wymagań.
    """
    job = get_job(job_id)
    if not job:
        return {}

    description = job.get("description", "")
    
    # 1. ATS Keywords (z JSON w bazie)
    ats_keywords = []
    try:
        raw_ats = job.get("ats_keywords")
        if raw_ats:
            ats_keywords = json.loads(raw_ats) if isinstance(raw_ats, str) else raw_ats
    except (json.JSONDecodeError, TypeError):
        pass

    # 2. Heurystyka wymagań
    required_phrases = ["wymagane", "must-have", "oczekujemy"]
    nice_to_have_phrases = ["mile widziane", "nice to have"]
    
    def extract_phrases(text, phrases):
        found = []
        for phrase in phrases:
            # Prosta regex do wyłapywania linii lub zdań z frazą
            pattern = re.compile(rf"[^.?!]*{phrase}[^.?!]*[.?!]", re.IGNORECASE)
            found.extend(pattern.findall(text))
        return [f.strip() for f in found]

    required_skills = extract_phrases(description, required_phrases)
    nice_to_have = extract_phrases(description, nice_to_have_phrases)

    # 3. Seniority/Employment/Remote (z title/description/key_factors)
    seniority = None
    if any(s in job.get("title", "").lower() for s in ["senior", "sr."]):
        seniority = "Senior"
    elif "junior" in job.get("title", "").lower():
        seniority = "Junior"
    
    key_factors = {}
    try:
        raw_kf = job.get("key_factors")
        if raw_kf:
            key_factors = json.loads(raw_kf) if isinstance(raw_kf, str) else raw_kf
    except (json.JSONDecodeError, TypeError):
        pass

    return {
        "title": job.get("title"),
        "company": job.get("company"),
        "location": job.get("location"),
        "description": description,
        "ats_keywords": ats_keywords,
        "required_skills": required_skills,
        "nice_to_have": nice_to_have,
        "seniority": seniority,
        "employment_type": key_factors.get("employment_type"),
        "remote_policy": key_factors.get("work_model")
    }

def match_profile_to_job(profile_id: int, job_id: int) -> list[dict]:
    """
    Porównuje profil kandydata z wymaganiami oferty.
    """
    profile = fetch_one("SELECT * FROM master_career_profile WHERE id=?", (profile_id,))
    if not profile:
        return []

    requirements = analyze_job_requirements(job_id)
    if not requirements:
        return []

    # Połącz dane profilu w jeden duży ciąg do wyszukiwania
    profile_text = f"{profile.get('skills', '')} {profile.get('summary', '')} {profile.get('projects', '')} {profile.get('certifications', '')}".lower()
    experience_text = profile.get('achievements', '').lower()

    # Wymagania do sprawdzenia (prosta lista)
    checks = requirements.get("required_skills", []) + requirements.get("ats_keywords", [])
    
    matches = []
    for req in checks:
        req_clean = req.lower()
        if req_clean in profile_text:
            matches.append({
                "requirement": req,
                "candidate_match": "Znaleziono w profilu",
                "confidence": "SILNY",
                "evidence": "Obecne w umiejętnościach lub podsumowaniu"
            })
        elif req_clean in experience_text:
            matches.append({
                "requirement": req,
                "candidate_match": "Znaleziono w doświadczeniu",
                "confidence": "CZĘŚCIOWY",
                "evidence": "Wzmiankowane w osiągnięciach/doświadczeniu"
            })
        else:
            matches.append({
                "requirement": req,
                "candidate_match": None,
                "confidence": "BRAK",
                "evidence": "Brak bezpośredniego odniesienia w profilu"
            })
    return matches
