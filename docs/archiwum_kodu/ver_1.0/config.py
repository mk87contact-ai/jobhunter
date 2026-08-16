import os
import sys
from dotenv import load_dotenv

load_dotenv()

# --- Lokalizacja i profil kandydata --------------------------------------
MY_LOCATION = os.getenv("MY_LOCATION", "Polska")

CANDIDATE_PROFILE = {
    "skills": [
        "ratownictwo medyczne", "praca pod presją", "obsługa pojazdów uprzywilejowanych",
        "product management", "zarządzanie produktem", "wyroby medyczne",
        "antyseptyka", "higiena szpitalna", "dezynfekcja",
        "B2B", "B2G", "przetargi publiczne", "KIO",
        "psychologia menedżerska", "zarządzanie zespołem",
        "wynajem maszyn", "sprzątanie specjalistyczne", "logistyka",
        "szkolenia", "first aid", "pierwsza pomoc"
    ],
    "experience": [
        {"role": "Ratownik medyczny", "years": 10, "domain": "pogotowie ratunkowe"},
        {"role": "Product Manager", "years": "kilka", "domain": "wyroby medyczne/higiena szpitalna"},
        {"role": "Właściciel firmy", "years": 16, "domain": "usługi B2B/B2G, wynajem maszyn, sprzątanie"}
    ],
    "industries": ["medical devices", "healthcare", "B2B services", "emergency services"],
    "education": "psychologia menedżerska (Akademia WSB)",
    "certifications": ["prawo jazdy kat. B", "prawo jazdy kat. C", "pojazdy uprzywilejowane"],
    "languages": {"polski": "native", "angielski": "co najmniej B2"},
    "location_preference": "Polska (zdalna/hybrydowa/stacjonarna)",
    "work_preferences": ["zdalna", "hybrydowa", "stacjonarna"],
    "salary_expectations": "adekwatne do rynku"
}

CAREER_PATHS = {
    "MedicalProduct": [
        "ultrasound", "USG", "medical device sales", "product manager wyroby medyczne",
        "dezynfekcja", "antyseptyka", "higiena szpitalna", "KAM szpitale",
        "przedstawiciel medyczny", "sprzęt medyczny", "clinical specialist"
    ],
    "CrisisEmergency": [
        "business continuity", "zarządzanie kryzysowe", "szkolenia pierwsza pomoc",
        "emergency response", "ratownik medyczny", "PPE", "sprzęt ratowniczy",
        "BHP", "koordynator bezpieczeństwa"
    ],
    "FleetLogistics": [
        "fleet manager", "logistyka medyczna", "transport leków",
        "pojazdy uprzywilejowane", "kat. C", "flota pojazdów specjalnych",
        "menedżer floty"
    ],
    "B2BManagement": [
        "business development manager medyczny", "project manager sprzątanie",
        "wynajem maszyn", "B2G", "prawo zamówień publicznych",
        "psychologia zarządzania", "doradca biznesowy", "B2B"
    ]
}

ALL_KEYWORDS = list(set(kw.lower() for keywords in CAREER_PATHS.values() for kw in keywords))

EXCLUDED_LOCATIONS = [
    "london", "new york", "berlin", "remote anywhere",
    "worldwide", "global", "niemcy", "anglia", "usa", "united states"
]

# --- API keys --------------------------------------------------------------
ADZUNA_APP_ID = os.getenv("ADZUNA_APP_ID")
ADZUNA_APP_KEY = os.getenv("ADZUNA_APP_KEY")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# UWAGA (audyt): "gemini-1.5-flash" jest wycofany. Model jest konfigurowalny
# przez zmienną środowiskową, żeby migracja przy kolejnym wycofaniu Google
# nie wymagała zmian w kodzie — tylko w .env.
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash-lite")

# Limit zapytań/min do Gemini (darmowy tier ma twarde limity RPM) — używany
# w scorer.py/main.py do throttlingu pętli.
GEMINI_RPM_LIMIT = int(os.getenv("GEMINI_RPM_LIMIT", "10"))

ANALYSIS_VERSION = "1.2"  # podbite po drugiej turze audytu (dedup upsert, weryfikacja modelu)

REQUIRED_ENV_VARS = ["GEMINI_API_KEY"]


def validate_config():
    """Sprawdza krytyczne zmienne środowiskowe przed startem. Fail-fast
    zamiast ciche wywalanie się w środku przetwarzania 50 ofert."""
    missing = [v for v in REQUIRED_ENV_VARS if not os.getenv(v)]
    if missing:
        print(f"[CONFIG] Brakuje wymaganych zmiennych środowiskowych: {', '.join(missing)}")
        print("[CONFIG] Uzupełnij plik .env na podstawie .env.example.")
        sys.exit(1)
    if not ADZUNA_APP_ID or not ADZUNA_APP_KEY:
        print("[CONFIG] Ostrzeżenie: brak ADZUNA_APP_ID/ADZUNA_APP_KEY — zachowanie fetchers.py "
              "w tym przypadku nie było audytowane (plik nie został dostarczony).")

    # Heurystyka, NIE twarda reguła — Google zmieniał format kluczy w
    # przeszłości, więc to tylko wczesne ostrzeżenie, nie blokada.
    if GEMINI_API_KEY and not GEMINI_API_KEY.startswith("AIza"):
        print("[CONFIG] Ostrzeżenie: GEMINI_API_KEY nie zaczyna się od typowego "
              "prefiksu 'AIza' — sprawdź, czy klucz jest poprawny.")
