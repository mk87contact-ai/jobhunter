import os
from pathlib import Path
from dotenv import load_dotenv

env_path = os.getenv("JOBHUNTER_ENV", Path(__file__).parent / ".env")
load_dotenv(env_path)

MY_LOCATION = os.getenv("MY_LOCATION", "Polska")

CANDIDATE_PROFILE = {
    "skills": [
        "ratownictwo medyczne", "product management", "wyroby medyczne",
        "B2B", "B2G", "przetargi publiczne", "psychologia menedżerska",
        "wynajem maszyn", "logistyka", "szkolenia"
    ],
    "experience": [
        {"role": "Ratownik medyczny", "years": 10},
        {"role": "Product Manager", "domain": "wyroby medyczne"},
        {"role": "Właściciel firmy", "years": 16, "domain": "B2B/B2G"}
    ],
    "industries": ["medical devices", "healthcare", "B2B services"],
    "certifications": ["prawo jazdy kat. B", "kat. C", "pojazdy uprzywilejowane"],
    "languages": {"polski": "native", "angielski": "B2"},
}

CAREER_PATHS = {
    "MedicalProduct": ["ultrasound", "USG", "medical device sales", "product manager medyczny",
                       "dezynfekcja", "higiena szpitalna", "KAM szpitale", "przedstawiciel medyczny", "medyczne", "healthcare", "sprzęt medyczny", "opiekun medyczny", "rejestratorka medyczna", "diagnosta", "ratownictwo"],
    "CrisisEmergency": ["business continuity", "zarządzanie kryzysowe", "szkolenia pierwsza pomoc",
                        "emergency response", "ratownik medyczny", "BHP", "bezpieczeństwo", "safety", "ratownictwo", "ochrona", "strażak"],
    "FleetLogistics": ["fleet manager", "logistyka medyczna", "transport leków",
                       "pojazdy uprzywilejowane", "kat. C", "menedżer floty", "kierowca", "magazynier", "prawo jazdy kat. C", "spedycja", "zarządzanie flotą"],
    "B2BManagement": ["business development manager medyczny", "project manager", "B2G",
                      "prawo zamówień publicznych", "doradca biznesowy", "sprzedaż", "sales", "account manager", "key account", "handlowiec", "przedstawiciel handlowy", "B2B", "przetargi"]
}

ALL_KEYWORDS = list(set(kw.lower() for kwlist in CAREER_PATHS.values() for kw in kwlist))
EXCLUDED_LOCATIONS = ["london", "new york", "berlin", "niemcy", "anglia", "usa"]

ADZUNA_APP_ID = os.getenv("ADZUNA_APP_ID")
ADZUNA_APP_KEY = os.getenv("ADZUNA_APP_KEY")
ADZUNA_CATEGORY = os.getenv("ADZUNA_CATEGORY", "")
ADZUNA_COUNTRY = os.getenv("ADZUNA_COUNTRY", "pl")
MAX_ADZUNA_QUERY_WORDS = 6

# Nowe – konfiguracja AI
AI_PROVIDER = os.getenv("AI_PROVIDER", "gemini").lower()
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.1-flash-lite")
GEMINI_RPM_LIMIT = int(os.getenv("GEMINI_RPM_LIMIT", "10"))

URL_STRIP_PARAMS = os.getenv("URL_STRIP_PARAMS",
    "utm_source,utm_medium,utm_campaign,utm_term,utm_content,fbclid,gclid,ref,source,r").split(",")

ANALYSIS_VERSION = "1.7-groq"
FREE_TIER_ONLY = os.getenv("FREE_TIER_ONLY", "true").lower() == "true"

# Konfiguracja lokalna (RockAndWorkLocal)
HOME_LOCATION = "41-300 Dąbrowa Górnicza, ul. Krasińskiego"
PRIMARY_CITY = "Dąbrowa Górnicza"
PRIMARY_VOIVODESHIP = "śląskie"
MOBILE_VOIVODESHIPS_SCOPE = ["śląskie", "małopolskie", "opolskie", "świętokrzyskie"]
MAX_RADIUS_KM = 100
ROCK_AND_WORK_KEYWORDS = ["zlecenie", "usługi", "transport", "logistyka", "montaż", "serwis", "B2B", "freelance"]

# Podział słów kluczowych na szerokie (do zapytań API) i filtrujące
BROAD_KEYWORDS = ["sprzedaż", "manager", "medyczny", "B2B", "logistyka", "ratownictwo"] + ROCK_AND_WORK_KEYWORDS

# Konfiguracja SerpApi
SERPAPI_ENABLED = os.getenv("SERPAPI_ENABLED", "false").lower() == "true"
SERPAPI_API_KEY = os.getenv("SERPAPI_API_KEY")
SERPAPI_SEARCH_QUERY = os.getenv("SERPAPI_SEARCH_QUERY", " ".join(BROAD_KEYWORDS))
SERPAPI_LOCATION = os.getenv("SERPAPI_LOCATION", "Dąbrowa Górnicza, Silesian, Poland")
SERPAPI_LANGUAGE = os.getenv("SERPAPI_LANGUAGE", "pl")
SERPAPI_COUNTRY = os.getenv("SERPAPI_COUNTRY", "pl")

# Brevo Configuration
BREVO_API_KEY = os.getenv("BREVO_API_KEY")
BREVO_SMTP_SERVER = os.getenv("BREVO_SMTP_SERVER", "smtp-relay.brevo.com")
BREVO_SMTP_PORT = int(os.getenv("BREVO_SMTP_PORT", "587"))
BREVO_SMTP_USER = os.getenv("BREVO_SMTP_USER")
BREVO_SMTP_PASSWORD = os.getenv("BREVO_SMTP_PASSWORD")
BREVO_FROM_EMAIL = os.getenv("BREVO_FROM_EMAIL", "bot@jobhunter.example.com")

# Pełna lista do filtrowania (istniejąca ALL_KEYWORDS)
FILTER_KEYWORDS = ALL_KEYWORDS

# Połączenie bez duplikatów
ALL_KEYWORDS = list(dict.fromkeys(BROAD_KEYWORDS + FILTER_KEYWORDS))

# Limit przetwarzanych ofert przy jednym uruchomieniu
MAX_OFFERS_PER_RUN = int(os.getenv("MAX_OFFERS_PER_RUN", "10"))
GROQ_RPM_LIMIT = int(os.getenv("GROQ_RPM_LIMIT", "7"))
ADZUNA_MAX_PAGES = int(os.getenv("ADZUNA_MAX_PAGES", "1"))
AI_CACHE_ENABLED = os.getenv("AI_CACHE_ENABLED", "true").lower() == "true"
ALERT_THRESHOLD_GROQ_DAILY = int(os.getenv("ALERT_THRESHOLD_GROQ_DAILY", "300"))
ALERT_THRESHOLD_ADZUNA_DAILY = int(os.getenv("ALERT_THRESHOLD_ADZUNA_DAILY", "30"))
ALERT_THRESHOLD_SERPAPI_MONTHLY = int(os.getenv("ALERT_THRESHOLD_SERPAPI_MONTHLY", "200"))