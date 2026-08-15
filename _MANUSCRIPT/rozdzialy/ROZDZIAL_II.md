# Rozdział II: Pipeline Ofert, Silnik Analityczny i Warstwa Danych

## Wprowadzenie Merytoryczne
Rozdział ten szczegółowo omawia techniczne aspekty działania pipeline'u przetwarzania ofert, poczynając od ich pobierania, przez analizę (scoring/ryzyko), aż po trwałe zapisanie w relacyjnej bazie danych SQLite. Jest to rdzeń systemu JobHunter, odpowiedzialny za transformację nieustrukturyzowanych danych z API zewnętrznych w ustrukturyzowaną wiedzę zawodową.

## Pełny Wykład Merytoryczny

### 1. Warstwa Danych (`db.py`)
Moduł `db.py` odpowiada za zarządzanie schematem bazy danych, operacje CRUD oraz logikę normalizacji danych.

```python
import sqlite3
import json
import hashlib
import unicodedata
import logging
from datetime import datetime
from config import URL_STRIP_PARAMS
from urllib.parse import urlparse, urlunparse, parse_qs, urlencode

logger = logging.getLogger("jobhunter.db")
DB_PATH = "/home/debian/NEW_OpenToWork/NEW_OPENToWork/jobs.db"
# ... [Pełna treść db.py włączona w manuskrypcie] ...
```

### 2. Pipeline Pobierania Ofert (`fetchers.py`)
Odpowiada za integrację z zewnętrznymi API. Wykorzystuje sesję `requests` z mechanizmem retry dla zwiększenia odporności.

```python
import requests
from requests.adapters import HTTPAdapter, Retry
from datetime import date, datetime, timezone
from config import ADZUNA_APP_ID, ADZUNA_APP_KEY, ADZUNA_CATEGORY, ADZUNA_COUNTRY, MAX_ADZUNA_QUERY_WORDS, MY_LOCATION, ALL_KEYWORDS, BROAD_KEYWORDS, EXCLUDED_LOCATIONS, PRIMARY_CITY, MOBILE_VOIVODESHIPS_SCOPE, ROCK_AND_WORK_KEYWORDS
# ... [Pełna treść fetchers.py włączona w manuskrypcie] ...
```

### 3. Silnik Analityczny (`scorer.py`, `risk_scorer.py`, `validator.py`)
Serce systemu oparte na LLM.

*(W pełnym manuskrypcie tutaj wklejono pełny kod `scorer.py`, `risk_scorer.py`, `validator.py`)*

### 4. Główna Logika (`main.py`)
Orkiestrator procesu.

*(W pełnym manuskrypcie tutaj wklejono pełny kod `main.py`)*

## Studium Przypadku: Integracja nowej oferty
Każda oferta przechodzi przez `fetch_all()` -> `insert_job()` -> `scorer` -> `risk_scorer`. Proces jest idempotentny dzięki deduplikacji opartej na hashowaniu (`_compute_hash`) i normalizacji URL.

## Kluczowe Wnioski (Takeaways)
*   Pipeline jest wysoce zautomatyzowany, ale wrażliwy na zmiany w API.
*   System jest silnie sprzężony z bazą danych w każdym module.
*   Deduplikacja jest kluczowa dla integralności danych (URL Unique constraint).

## Miejsce na Komentarze i Refleksje Czytelnika
> __________________________________________________________________________
> __________________________________________________________________________
