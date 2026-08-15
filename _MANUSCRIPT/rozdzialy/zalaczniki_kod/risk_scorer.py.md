# Załącznik: risk_scorer.py
Ścieżka: /home/debian/NEW_OpenToWork/NEW_OPENToWork/risk_scorer.py

## Opis
Moduł systemu JobHunter.

## Kod źródłowy
```python
import re
from datetime import datetime

RISK_ENGINE_VERSION = "1.0"

def score_risk(job_dict: dict) -> dict:
    """
    Czysta funkcja: analizuje ofertę i zwraca ocenę ryzyka.
    """
    description = job_dict.get("description") or ""
    company = job_dict.get("company") or ""
    
    # Normalizacja
    salary_min = job_dict.get("salary_min")
    salary_max = job_dict.get("salary_max")
    
    # Sygnały
    signals = [0] * 9
    
    # signal_1: prośba o dane finansowe/dokumenty
    if any(phrase in description.lower() for phrase in ["podaj dane", "dane do przelewu", "dokumenty przed", "konto bankowe", "zdjęcie dowodu", "pesel"]):
        signals[0] = 1
        
    # signal_2: zakup sprzętu
    if any(phrase in description.lower() for phrase in ["zakup sprzętu", "opłata startowa", "wpłata startowa", "kup", "zainwestuj"]):
        signals[1] = 1
        
    # signal_3: brak firmy
    if not company or company.strip() == "" or company.strip().lower() == "nieznana":
        signals[2] = 1
        
    # signal_4: natychmiastowa oferta
    if any(phrase in description.lower() for phrase in ["bez rozmowy", "od ręki", "natychmiastowa oferta", "szybka oferta"]):
        signals[3] = 1
        
    # signal_5: presja czasowa
    if any(phrase in description.lower() for phrase in ["tylko dziś", "ostatnie miejsce", "pilne", "do końca", "nie zwlekaj"]):
        signals[4] = 1
        
    # signal_6: prywatny email
    email_pattern = r'[a-zA-Z0-9._%+-]+@(gmail|yahoo|wp|interia|o2|onet)\.(com|pl)'
    if re.search(email_pattern, description.lower()) or re.search(email_pattern, company.lower()) or re.search(email_pattern, job_dict.get("url", "").lower()):
        signals[5] = 1
        
    # signal_7: krótki opis
    if len(re.sub(r'<[^>]+>', '', description)) < 150:
        signals[6] = 1
        
    # signal_8: anomalie językowe
    desc_clean = re.sub(r'<[^>]+>', '', description)
    if "..." in desc_clean or "....." in desc_clean or "  " in desc_clean:
        signals[7] = 1
    elif len(desc_clean) > 300 and not re.search(r'[ąćęłńóśźż]', desc_clean.lower()):
        signals[7] = 1
        
    # signal_9: wynagrodzenie
    if (salary_min and salary_min > 50000) or (salary_max and salary_max > 100000) or (salary_min is None and salary_max is None):
        signals[8] = 1
        
    total_score = sum(signals)
    if total_score >= 9:
        risk_level = "Wysokie"
    elif total_score >= 4:
        risk_level = "Średnie"
    else:
        risk_level = "Niskie"
        
    return {
        "signals": signals,
        "total_score": total_score,
        "risk_level": risk_level,
        "risk_engine_version": RISK_ENGINE_VERSION,
        "risk_scored_at": datetime.now().isoformat()
    }

```
