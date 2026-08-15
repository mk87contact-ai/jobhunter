import json, time, re, logging
import requests
from jsonschema import validate, ValidationError
from config import AI_PROVIDER, GROQ_API_KEY, GROQ_MODEL, CANDIDATE_PROFILE, GROQ_RPM_LIMIT
from validator import validate_analysis, fallback_analysis
from rate_limiter import GroqRateLimiter
from datetime import datetime

logger = logging.getLogger("jobhunter.scorer")
limiter = GroqRateLimiter(GROQ_RPM_LIMIT)

def _parse_retry_after(value):
    """Zwraca liczbę sekund z nagłówka Retry-After."""
    if not value:
        return 60
    try:
        return int(value)
    except (ValueError, TypeError):
        try:
            from email.utils import parsedate_to_datetime
            dt = parsedate_to_datetime(value)
            return max(1, int((dt - datetime.now(tz=dt.tzinfo)).total_seconds()))
        except Exception:
            return 60

SYSTEM_PROMPT = f"""Jesteś asystentem oceny ofert pracy. Profil kandydata:
Umiejętności: {', '.join(CANDIDATE_PROFILE['skills'])}
Doświadczenie: {json.dumps(CANDIDATE_PROFILE['experience'], ensure_ascii=False)}
Branże: {', '.join(CANDIDATE_PROFILE['industries'])}
Certyfikaty: {', '.join(CANDIDATE_PROFILE['certifications'])}
Preferencje: praca w Polsce, zdalna/hybrydowa/stacjonarna.

Przeanalizuj ofertę i zwróć TYLKO poprawny JSON:
{{
  "score": <liczba 0-100>,
  "classification": "<Strong Fit|Good Fit|Weak Fit|Poor Fit>",
  "confidence": <liczba 0-100>,
  "score_reason": "<krótkie uzasadnienie>",
  "ats_keywords": ["<słowo1>", "<słowo2>"],
  "company_analysis": {{"report":"<analiza>", "confidence":"<HIGH|MEDIUM|LOW|UNKNOWN>"}},
  "key_factors": {{"salary":null, "work_model":"", "location":"", "requirements":[], "benefits":[]}}
}}
Zasady:
- confidence < 50 jeśli opis < 200 znaków
- confidence -15 jeśli brak widełek płacowych
- ats_keywords TYLKO słowa występujące w ogłoszeniu
"""

ANALYSIS_SCHEMA = {
    "type": "object",
    "properties": {
        "score": {"type": "number", "minimum": 0, "maximum": 100},
        "classification": {"type": "string", "enum": ["Strong Fit", "Good Fit", "Weak Fit", "Poor Fit"]},
        "confidence": {"type": "number", "minimum": 0, "maximum": 100},
        "score_reason": {"type": "string"},
        "ats_keywords": {"type": "array", "items": {"type": "string"}},
        "company_analysis": {
            "type": "object",
            "properties": {
                "report": {"type": "string"},
                "confidence": {"type": "string", "enum": ["HIGH", "MEDIUM", "LOW", "UNKNOWN"]}
            },
            "required": ["report", "confidence"]
        },
        "key_factors": {"type": "object"}
    },
    "required": ["score", "classification", "confidence", "score_reason",
                 "ats_keywords", "company_analysis", "key_factors"]
}

def fallback_analysis(reason="", is_429=False):
    result = {
        "score": 0,
        "classification": "Poor Fit",
        "confidence": 0,
        "score_reason": f"Błąd analizy: {reason}",
        "ats_keywords": [],
        "company_analysis": {"report": "Brak danych", "confidence": "UNKNOWN"},
        "key_factors": {"salary": None, "work_model": "", "location": "", "requirements": [], "benefits": []},
        "is_fallback": True
    }
    if is_429:
        result["is_429"] = True
    return result

def _extract_json(text):
    if not text: return None
    text = text.strip()
    if text.startswith("```"):
        parts = text.split("```")
        for p in parts:
            p = p.strip()
            if p.startswith("{") and p.endswith("}"):
                text = p
                break
    start = text.find('{')
    end = text.rfind('}')
    if start == -1 or end == -1 or end <= start:
        return None
    candidate = text[start:end+1]
    try:
        return json.loads(candidate)
    except json.JSONDecodeError:
        fixed = re.sub(r',\s*}', '}', candidate)
        fixed = re.sub(r',\s*]', ']', fixed)
        try:
            return json.loads(fixed)
        except json.JSONDecodeError:
            return None

def analyze_job(title, company, description):
    desc_short = (description or "")[:1500]
    prompt_user = f"Tytuł: {title}\nFirma: {company}\nOpis: {desc_short}"

    if AI_PROVIDER != "groq":
        logger.error("Obecnie wspierany jest tylko provider 'groq'.")
        return fallback_analysis("Nieprawidłowy AI_PROVIDER")

    if not GROQ_API_KEY:
        return fallback_analysis("Brak GROQ_API_KEY w .env")

    max_attempts = 3
    backoff = 5

    for attempt in range(1, max_attempts + 1):
        # Czekaj zgodnie z limitem RPM
        limiter.wait_if_needed()

        try:
            headers = {
                "Authorization": f"Bearer {GROQ_API_KEY}",
                "Content-Type": "application/json"
            }
            payload = {
                "model": GROQ_MODEL,
                "messages": [
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": prompt_user}
                ],
                "temperature": 0.1,
                "max_tokens": 400,
                "response_format": {"type": "json_object"}
            }
            resp = requests.post(
                "https://api.groq.com/openai/v1/chat/completions",
                headers=headers, json=payload, timeout=30
            )

            if resp.status_code == 429:
                retry_after = _parse_retry_after(resp.headers.get("Retry-After"))
                if retry_after > 120:
                    logger.warning(
                        f"Prawdopodobny dzienny limit Groq wyczerpany "
                        f"(Retry-After={retry_after}s) – przerywam."
                    )
                    return fallback_analysis("Dzienny limit Groq przekroczony")
                # Krótki limit – czekaj i ponów
                wait_time = retry_after + 0.5
                logger.warning(
                    f"Groq 429 (Retry-After={retry_after}s) – czekam {wait_time:.1f}s"
                )
                time.sleep(wait_time)
                limiter.last_request_time = time.time()  # zaktualizuj po czekaniu
                continue

            if resp.status_code != 200:
                logger.error(f"Groq error {resp.status_code}: {resp.text[:200]}")
                if attempt < max_attempts:
                    time.sleep(backoff)
                    backoff *= 2
                    continue
                break

            data = resp.json()
            content = data["choices"][0]["message"]["content"]
            parsed = _extract_json(content)
            if parsed is None:
                raise ValueError("Brak JSON w odpowiedzi modelu")

            validate(instance=parsed, schema=ANALYSIS_SCHEMA)
            parsed["is_fallback"] = False
            return parsed

        except Exception as e:
            logger.warning(f"Próba {attempt}/{max_attempts} nieudana: {e}")
            if attempt < max_attempts:
                time.sleep(backoff)
                backoff *= 2
            else:
                break

    return fallback_analysis("Wszystkie próby nieudane")
