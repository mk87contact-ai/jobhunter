# Załącznik: validator.py
Ścieżka: /home/debian/NEW_OpenToWork/NEW_OPENToWork/validator.py

## Opis
Moduł systemu JobHunter.

## Kod źródłowy
```python
"""
Dodatkowa warstwa walidacji dla main.py.
Główna walidacja JSON Schema odbywa się w scorer.py.
Ten moduł zapewnia kompatybilność wsteczną i dodatkowe sprawdzenia.
"""
import json
import logging

logger = logging.getLogger("jobhunter.validator")

def validate_analysis(data):
    """Prosta walidacja pól wymaganych przez main.py."""
    if not isinstance(data, dict):
        logger.error("Nieprawidłowy typ danych – oczekiwano dict")
        return False, fallback_analysis("Invalid JSON type")

    required = [
        "score", "classification", "confidence", "score_reason",
        "ats_keywords", "company_analysis", "key_factors"
    ]
    for k in required:
        if k not in data:
            logger.error(f"Brak klucza: {k}")
            return False, fallback_analysis(f"Missing key: {k}")

    if not isinstance(data["score"], (int, float)) or not 0 <= data["score"] <= 100:
        logger.error(f"Nieprawidłowy score: {data.get('score')}")
        return False, fallback_analysis("Invalid score")

    valid_classes = ("Strong Fit", "Good Fit", "Weak Fit", "Poor Fit")
    if data["classification"] not in valid_classes:
        logger.warning(f"Nieprawidłowa klasyfikacja: {data['classification']} – naprawiam")
        data["classification"] = classify_score(data["score"])

    if not isinstance(data.get("confidence"), (int, float)) or not 0 <= data["confidence"] <= 100:
        data["confidence"] = 50

    if not isinstance(data.get("ats_keywords"), list):
        data["ats_keywords"] = []

    if isinstance(data.get("company_analysis"), dict):
        if "report" not in data["company_analysis"]:
            data["company_analysis"]["report"] = "Brak danych"
        if "confidence" not in data["company_analysis"]:
            data["company_analysis"]["confidence"] = "UNKNOWN"
    else:
        data["company_analysis"] = {
            "report": "Brak danych",
            "confidence": "UNKNOWN"
        }

    if not isinstance(data.get("key_factors"), dict):
        data["key_factors"] = {}

    return True, data

def fallback_analysis(reason=""):
    return {
        "score": 0,
        "classification": "Poor Fit",
        "confidence": 0,
        "score_reason": f"Błąd walidacji: {reason}",
        "ats_keywords": [],
        "company_analysis": {
            "report": "Brak danych",
            "confidence": "UNKNOWN"
        },
        "key_factors": {}
    }

def classify_score(s):
    if s >= 85:
        return "Strong Fit"
    elif s >= 70:
        return "Good Fit"
    elif s >= 55:
        return "Weak Fit"
    return "Poor Fit"

```
