def validate_analysis(data):
    """Waliduje odpowiedź z Gemini. Zwraca (True, cleaned_data) lub (False, fallback_data)."""
    if not isinstance(data, dict):
        return False, fallback_analysis("Invalid JSON type")

    required_keys = ["score", "classification", "confidence", "score_reason",
                      "ats_keywords", "company_analysis", "key_factors"]
    for key in required_keys:
        if key not in data:
            return False, fallback_analysis(f"Missing key: {key}")

    if not isinstance(data["score"], (int, float)) or not (0 <= data["score"] <= 100):
        return False, fallback_analysis("Invalid score")
    data["score"] = int(data["score"])

    if data["classification"] not in ["Strong Fit", "Good Fit", "Weak Fit", "Poor Fit"]:
        data["classification"] = classify_score(data["score"])

    if not isinstance(data["confidence"], (int, float)) or not (0 <= data["confidence"] <= 100):
        data["confidence"] = 50
    else:
        data["confidence"] = int(data["confidence"])

    if not isinstance(data.get("score_reason"), str):
        data["score_reason"] = ""

    # ATS keywords: musi być lista stringów
    kw = data.get("ats_keywords")
    if not isinstance(kw, list):
        data["ats_keywords"] = []
    else:
        data["ats_keywords"] = [str(k) for k in kw if isinstance(k, (str, int, float))]

    # Company analysis
    comp = data.get("company_analysis")
    if not isinstance(comp, dict):
        comp = {}
    data["company_analysis"] = {
        "report": comp.get("report") if isinstance(comp.get("report"), str) else "Brak danych",
        "confidence": comp.get("confidence") if comp.get("confidence") in
        ("HIGH", "MEDIUM", "LOW", "UNKNOWN") else "UNKNOWN",
    }

    # Key factors — wymuszamy sensowne typy dla znanych podpól
    kf = data.get("key_factors")
    if not isinstance(kf, dict):
        kf = {}
    clean_kf = dict(kf)
    for list_field in ("requirements", "benefits"):
        val = clean_kf.get(list_field)
        if not isinstance(val, list):
            clean_kf[list_field] = []
        else:
            clean_kf[list_field] = [str(v) for v in val]
    data["key_factors"] = clean_kf

    return True, data


def fallback_analysis(reason=""):
    return {
        "score": 0,
        "classification": "Poor Fit",
        "confidence": 0,
        "score_reason": f"Błąd analizy: {reason}",
        "ats_keywords": [],
        "company_analysis": {"report": "Brak danych", "confidence": "UNKNOWN"},
        "key_factors": {}
    }


def classify_score(score):
    if score >= 85:
        return "Strong Fit"
    elif score >= 70:
        return "Good Fit"
    elif score >= 55:
        return "Weak Fit"
    else:
        return "Poor Fit"
