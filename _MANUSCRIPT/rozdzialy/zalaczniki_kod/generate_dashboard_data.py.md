# Załącznik: generate_dashboard_data.py
Ścieżka: /home/debian/NEW_OpenToWork/NEW_OPENToWork/generate_dashboard_data.py

## Opis
Moduł systemu JobHunter.

## Kod źródłowy
```python
import sqlite3
import json
import os
from datetime import datetime

# Ścieżka bazowa
DB_PATH = "/home/debian/NEW_OpenToWork/NEW_OPENToWork/jobs.db"
OUTPUT_PATH = "/home/debian/NEW_OpenToWork/NEW_OPENToWork/dashboard_data.json"

def get_data():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    
    # Funnel
    c.execute("SELECT COUNT(*) as count FROM jobs")
    fetched = c.fetchone()['count']
    c.execute("SELECT COUNT(*) as count FROM jobs WHERE score IS NOT NULL")
    scored = c.fetchone()['count']
    c.execute("SELECT COUNT(*) as count FROM jobs WHERE classification != 'Poor Fit'")
    veto = c.fetchone()['count']
    c.execute("SELECT COUNT(*) as count FROM jobs WHERE classification = 'Strong Fit'")
    strong = c.fetchone()['count']
    
    # Risk factors
    c.execute("SELECT COUNT(*) as count FROM risk_factors")
    risk_jobs = c.fetchone()['count']
    
    # Match rate (score > 0)
    c.execute("SELECT AVG(score) as avg_score, AVG(salary_min) as avg_min, AVG(salary_max) as avg_max FROM jobs WHERE score IS NOT NULL AND score > 0")
    row = c.fetchone()
    avg_score = row['avg_score'] or 0
    avg_min = row['avg_min'] or 0
    avg_max = row['avg_max'] or 0
    
    conn.close()
    
    from db import compute_funnel_metrics
    funnel_metrics = compute_funnel_metrics()
    
    # Map to dashboard structure
    data = {
        "meta": {
            "programName": "JOBHUNTER",
            "subtitle": "Career Intelligence CRM",
            "organization": "Michał Kosiński"
        },
        "funnel": [
            {"label": "Oferty pobrane", "value": fetched},
            {"label": "Oferty ocenione", "value": scored},
            {"label": "Oferty po filtrze Veto", "value": veto},
            {"label": "Oferty TOP-match", "value": strong}
        ],
        "kpis": [
            {"label": "Średni Match Rate", "value": f"{avg_score:.1f}%", "format": "percent"},
            {"label": "Średnie Widełki (Min/Max)", "value": f"{avg_min/1000:.0f}k - {avg_max/1000:.0f}k", "format": "currency"},
            {"label": "Wskaźnik Ryzyka", "value": f"{risk_jobs}", "format": "number"},
            {"label": "Efektywność (Top-Match)", "value": f"{strong}", "format": "number"},
            {"label": "Response Rate", "value": f"{funnel_metrics['response_rate']:.1f}%", "format": "percent"},
            {"label": "Interview Rate", "value": f"{funnel_metrics['interview_rate']:.1f}%", "format": "percent"}
        ],
        "monthly": [],
        "recruitmentPipeline": {"cards": [
            {"title": "Job Intelligence", "description": "Analiza rynku i ofert"},
            {"title": "Career Profile", "description": "Dopasowanie do persony"},
            {"title": "Document Factory", "description": "Generowanie CV i listów"},
            {"title": "CRM Pipeline", "description": "Zarządzanie procesem"}
        ]},
        "financial": {"hidden": True},
        "insights": ["System gotowy do pracy.", "Uzupełnij moduły FAZY F."]
    }
    return data

if __name__ == "__main__":
    data = get_data()
    with open(OUTPUT_PATH, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=4, ensure_ascii=False)
    print(f"Dane dashboardu zapisane w {OUTPUT_PATH}")

```
