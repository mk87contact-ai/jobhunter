# Załącznik: content_library.py
Ścieżka: /home/debian/NEW_OpenToWork/NEW_OPENToWork/content_library.py

## Opis
Moduł systemu JobHunter.

## Kod źródłowy
```python
import db
import json
from datetime import datetime

def _calculate_quality_score(record: dict) -> float:
    """Prosty heurystyk oceny jakości treści."""
    score = 0.0
    description = record.get("description", "")
    bullets = record.get("bullets", [])
    keywords = record.get("keywords", [])
    
    if len(description) > 200:
        score += 40.0
    elif len(description) > 50:
        score += 20.0
        
    if bullets and len(bullets) > 0:
        score += 30.0
        
    if keywords and len(keywords) > 0:
        score += 30.0
        
    return min(score, 100.0)

def add_content(record: dict) -> bool:
    """Dodaje treść do biblioteki."""
    if not record.get("content_id"):
        return False
        
    quality_score = _calculate_quality_score(record)
    
    query = '''INSERT INTO content_library 
               (content_id, content_type, title, description, bullets, keywords, 
                evidence_id, evidence_file_path, quality_score, status, created_at, updated_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)'''
    params = (
        record.get("content_id"), record.get("content_type"), record.get("title"),
        record.get("description"), json.dumps(record.get("bullets", [])),
        json.dumps(record.get("keywords", [])), record.get("evidence_id"),
        record.get("evidence_file_path"), quality_score,
        record.get("status", "APPROVED"), datetime.now().isoformat(), datetime.now().isoformat()
    )
    return db.execute_query(query, params)

def update_content(content_id: str, updates: dict) -> bool:
    """Aktualizuje istniejącą treść."""
    existing = get_content(content_id)
    if not existing:
        return False
        
    # Przygotowanie pól do aktualizacji
    fields = []
    params = []
    
    for key, value in updates.items():
        if key in ["content_type", "title", "description", "bullets", "keywords", 
                    "evidence_id", "evidence_file_path", "status"]:
            fields.append(f"{key} = ?")
            if key in ["bullets", "keywords"]:
                params.append(json.dumps(value))
            else:
                params.append(value)
    
    if not fields:
        return False
        
    # Przelicz jakość jeśli opis, bullets lub keywords się zmieniły
    new_record = {**existing, **updates}
    new_quality = _calculate_quality_score(new_record)
    fields.append("quality_score = ?")
    params.append(new_quality)
    
    fields.append("updated_at = ?")
    params.append(datetime.now().isoformat())
    
    params.append(content_id)
    query = f"UPDATE content_library SET {', '.join(fields)} WHERE content_id = ?"
    
    return db.execute_query(query, tuple(params))

def get_content(content_id: str) -> dict | None:
    """Pobiera treść po ID."""
    row = db.fetch_one("SELECT * FROM content_library WHERE content_id = ?", (content_id,))
    if row:
        row['bullets'] = json.loads(row['bullets'] or '[]')
        row['keywords'] = json.loads(row['keywords'] or '[]')
    return row

def search_content(keywords: list[str], content_type: str = None) -> list[dict]:
    """Wyszukuje treść po słowach kluczowych."""
    query = "SELECT * FROM content_library WHERE 1=1"
    params = []
    
    if content_type:
        query += " AND content_type = ?"
        params.append(content_type)
        
    # Bardzo proste wyszukiwanie tekstowe po słowach kluczowych
    if keywords:
        for kw in keywords:
            query += " AND (keywords LIKE ? OR title LIKE ? OR description LIKE ?)"
            params.extend([f"%{kw}%", f"%{kw}%", f"%{kw}%"])
            
    rows = db.fetch_all(query, tuple(params))
    for row in rows:
        row['bullets'] = json.loads(row['bullets'] or '[]')
        row['keywords'] = json.loads(row['keywords'] or '[]')
    return rows

def list_content(status: str = None) -> list[dict]:
    """Listuje treść."""
    query = "SELECT * FROM content_library"
    params = []
    if status:
        query += " WHERE status = ?"
        params.append(status)
        
    rows = db.fetch_all(query, tuple(params))
    for row in rows:
        row['bullets'] = json.loads(row['bullets'] or '[]')
        row['keywords'] = json.loads(row['keywords'] or '[]')
    return rows

def increment_usage(content_id: str) -> bool:
    """Inkrementuje użycie treści."""
    return db.execute_query(
        "UPDATE content_library SET usage_count = usage_count + 1, updated_at = ? WHERE content_id = ?",
        (datetime.now().isoformat(), content_id)
    )

```
