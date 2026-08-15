import os
import sqlite3
import pytest
import json
import db

# Przekierowanie na bazę testową
TEST_DB = "/home/debian/NEW_OpenToWork/NEW_OPENToWork/test_jobs.db"
db.DB_PATH = TEST_DB

import content_library
import cv_factory
import personal_brand

@pytest.fixture(scope="module", autouse=True)
def setup_test_db():
    from db import init_db
    # Kopiujemy schemat z produkcyjnej bazy (tylko strukturę)
    if os.path.exists(TEST_DB):
        os.remove(TEST_DB)
        
    init_db()
    # Teraz tabela powinna być w test_jobs.db, ale init_db w db.py używa DB_PATH.
    # Muszę tymczasowo zmienić DB_PATH w db.py na TEST_DB.
    original_db_path = db.DB_PATH
    db.DB_PATH = TEST_DB
    init_db()
    
    # Dodajemy jedną testową ofertę
    conn = sqlite3.connect(TEST_DB)
    conn.execute('''INSERT INTO jobs (id, title, company, ats_keywords, url) 
                         VALUES (1, 'Test Engineer', 'Test Corp', '["Python", "SQL"]', 'http://test.com')''')
    
    conn.commit()
    conn.close()
    
    yield
    
    db.DB_PATH = original_db_path
    if os.path.exists(TEST_DB):
        os.remove(TEST_DB)

def test_content_library_crud():
    record = {
        "content_id": "ACH-001",
        "content_type": "achievement",
        "title": "Wdrożenie systemu X",
        "description": "Opis wdrożenia systemu X, który trwał ponad pół roku i przyniósł wymierne korzyści w postaci oszczędności czasu i pieniędzy dla całej organizacji. Projekt obejmował pełną analizę wymagań, projektowanie architektury, implementację oraz testy akceptacyjne użytkowników końcowych, co pozwoliło na płynne przejście na nowe rozwiązanie.", # > 200 chars
        "bullets": ["Zaoszczędzono 20% czasu", "Zautomatyzowano 5 procesów"],
        "keywords": ["Python", "Automation"],
        "evidence_id": "DOC-001"
    }
    
    # Add
    assert content_library.add_content(record) is True
    
    # Get
    item = content_library.get_content("ACH-001")
    assert item is not None
    assert item["title"] == "Wdrożenie systemu X"
    assert item["quality_score"] >= 90.0 # Powinno być 100 (desc > 200, bullets, keywords)
    
    # Search
    results = content_library.search_content(["Python"])
    assert len(results) > 0
    assert results[0]["content_id"] == "ACH-001"

def test_cv_generation():
    from db import init_db
    init_db()
    # Wymaga job_id=1 z setup_test_db
    cv = cv_factory.generate_cv(job_id=1, persona="TEST")
    assert cv != {}
    assert cv["job_id"] == 1
    assert cv["persona"] == "TEST"
    assert "sections" in cv
    assert cv["quality_checks"]["ats_score"] > 0 # Bo dodaliśmy achievement z "Python"

def test_personal_brand_post():
    # Dodajmy treść do wykorzystania
    content_library.add_content({
        "content_id": "INS-001",
        "content_type": "insight",
        "description": "Kluczem do sukcesu w AI jest czystość danych i iteracyjne podejście.",
        "bullets": [],
        "keywords": ["AI", "Data"]
    })
    
    draft = personal_brand.generate_post_draft("AI Trends", content_ids=["INS-001"])
    assert "error" not in draft
    assert "AI Trends" in draft["draft"]
    assert "Kluczem do sukcesu" in draft["draft"]
    assert draft["status"] == "DRAFT"
    
    # Plan
    assert personal_brand.plan_publication(draft["post_id"], "2026-09-01") is True

def test_personal_brand_comment_rejection():
    # Krótka aktywność -> SKIP
    res = personal_brand.generate_comment_draft("C-001", "Fajny post!")
    assert res["status"] == "SKIP"
    
    # Słaby komentarz (za krótki wygenerowany) - w obecnej implementacji 
    # generate_comment_draft tworzy dość długi szablon, więc trudno o < 80 bez zmian
    # Ale sprawdźmy czy funkcja działa dla dłuższej aktywności
    res2 = personal_brand.generate_comment_draft("C-001", "To jest bardzo długi post o tym jak ważne jest testowanie oprogramowania w dzisiejszych czasach.")
    assert "error" not in res2
    assert res2["status"] == "DRAFT"
