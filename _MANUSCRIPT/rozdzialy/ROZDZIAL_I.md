# Rozdział I: Wprowadzenie do systemu JobHunter (Career OS MVP)

## Wprowadzenie Merytoryczne
JobHunter to autorski system typu Career Intelligence & Career CRM, zaprojektowany w celu automatyzacji cyklu poszukiwania pracy. W obecnej fazie (MVP) system realizuje fundamenty: pozyskiwanie ofert z wielu źródeł, ich analityczną ocenę za pomocą AI oraz raportowanie wyników. Docelowo system ma ewoluować w pełny Career Operating System, wspierający kandydata od profilowania kariery, przez zarządzanie aplikacjami, aż po procesy onboardingowe i rozwój umiejętności.

## Pełny Wykład Merytoryczny

System opiera się na cyklicznym przetwarzaniu (`run_daily.sh`), które steruje głównym procesem (`main.py`). Architektura jest scentralizowana wokół bazy SQLite (`jobs.db`), która stanowi *Source of Truth* dla wszystkich danych o ofertach pracy, ryzyku oraz procesie aplikowania.

### Kluczowe komponenty:
1.  **Pipeline Produkcyjny:** Automatyzacja oparta na cronie, zapewniająca regularność zbierania danych.
2.  **Moduły API (Scrapery):** `fetchers.py` integruje dane z wielu źródeł (Adzuna, RemoteOK, Remotive).
3.  **Silnik Analityczny:** LLM (Groq) wykorzystywany do oceny ofert (`scorer.py`) oraz weryfikacji ryzyka (`risk_scorer.py`).
4.  **Warstwa Persystencji:** SQLite z dedykowanymi tabelami dla ofert, ryzyk, aplikacji i zadań.

### Kod źródłowy: main.py
```python
import sys
import time
import os
import signal
import logging
import random
from logging.handlers import RotatingFileHandler
from datetime import datetime
from config import (
    GEMINI_RPM_LIMIT, FREE_TIER_ONLY, GEMINI_MODEL, GEMINI_API_KEY, AI_PROVIDER, GROQ_API_KEY, MAX_OFFERS_PER_RUN
)
from db import init_db, insert_job, check_status, get_new_jobs, upsert_risk_factors, get_job
import risk_scorer
from fetchers import fetch_all
from scorer import analyze_job
from validator import validate_analysis
# ... (reszta kodu main.py, w tym pętla przetwarzania i integracja task_engine.py w sekcji PATCH)
```

### Kod źródłowy: fetchers.py
```python
import requests
from requests.adapters import HTTPAdapter, Retry
from datetime import date, datetime, timezone
from config import ADZUNA_APP_ID, ADZUNA_APP_KEY, ADZUNA_CATEGORY, ADZUNA_COUNTRY, MAX_ADZUNA_QUERY_WORDS, MY_LOCATION, ALL_KEYWORDS, BROAD_KEYWORDS, EXCLUDED_LOCATIONS, PRIMARY_CITY, MOBILE_VOIVODESHIPS_SCOPE, ROCK_AND_WORK_KEYWORDS
import logging
import time

logger = logging.getLogger("jobhunter.fetchers")
# ... (reszta kodu fetchers.py)
```

## Studium Przypadku: Typowy przepływ oferty
Oferta pobrana przez `fetchers.py` trafia do `main.py`, gdzie przechodzi proces deduplikacji. Następnie jest analizowana przez `scorer.py` (AI). Jeśli spełnia kryteria, zostaje zapisana do bazy wraz z oceną ryzyka i wynikami klasyfikacji (np. "Strong Fit"). Na końcu proces uruchamia generowanie raportów (`generate_report_html.py`, `generate_dashboard_data.py`).

## Kluczowe Wnioski (Takeaways)
*   System jest funkcjonalnym trackerem ofert.
*   Architektura wymaga przejścia z modelu skryptowego na obiektowy model domenowy.
*   Pętla zwrotna (feedback loop) z rynku jest obecnie ograniczona tylko do pozyskiwania danych.

## Miejsce na Komentarze i Refleksje Czytelnika
> *Czy system w obecnej formie wspiera Twoje długoterminowe cele zawodowe? Jakie dodatkowe dane pomogłyby Ci lepiej klasyfikować oferty?*
> __________________________________________________________________________
> __________________________________________________________________________
