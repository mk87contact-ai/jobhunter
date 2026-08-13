# Stan na dzień: 13 sierpnia 2026, na podstawie commitu: acc6983

## 1. Wprowadzenie
JobHunter to system automatyzacji procesów poszukiwania pracy, który pobiera oferty z portali (Adzuna, RemoteOK, Remotive), ocenia ich dopasowanie do profilu użytkownika za pomocą AI (Groq) i zapisuje w bazie SQLite oraz synchronizuje z arkuszem Excel (dashboard CRM).

## 2. Status implementacji

| Plik | Istnieje? | Ostatnia modyfikacja |
| :--- | :--- | :--- |
| config.py | Tak | 2026-08-13 |
| db.py | Tak | 2026-08-13 |
| fetchers.py | Tak | 2026-08-13 |
| scorer.py | Tak | 2026-08-13 |
| validator.py | Tak | 2026-08-12 |
| rate_limiter.py | Tak | 2026-08-13 |
| main.py | Tak | 2026-08-13 |
| report.py | Tak | 2026-08-12 |
| export_to_excel.py | Tak | 2026-08-13 |
| generate_report_html.py | Tak | 2026-08-13 |
| run_daily.sh | Tak | 2026-08-13 |
| setup_jobhunter_sheet.py | Tak | 2026-08-13 |
| tests/test_offline.py | Tak | 2026-08-13 |
| scripts/benchmark_live.py | Tak | 2026-08-13 |
| requirements.txt | Tak | 2026-08-12 |
| .env.example | Tak | 2026-08-13 |
| .gitignore | Tak | 2026-08-13 |
| Personalizacja_CV.xlsx | Tak | 2026-08-12 |
| JobHunter_Dashboard.xlsx | Tak | 2026-08-13 |

## 3. Architektura systemu
System działa w oparciu o cykl: 
Cron -> `run_daily.sh` (blokada `flock`) -> `main.py` (fetchers + scorer + db) -> `export_to_excel.py` -> `generate_report_html.py` -> `git commit`.

## 4. Konfiguracja (.env)

| Nazwa zmiennej | Wymagana? | Domyślna wartość | Opis |
| :--- | :--- | :--- | :--- |
| ADZUNA_APP_ID | Tak | - | ID aplikacji Adzuna API |
| ADZUNA_APP_KEY | Tak | - | Klucz aplikacji Adzuna API |
| ADZUNA_CATEGORY | Nie | (puste) | Tag kategorii Adzuna |
| ADZUNA_COUNTRY | Nie | pl | Kraj indeksu Adzuna |
| AI_PROVIDER | Tak | gemini | Dostawca AI (groq/gemini) |
| GROQ_API_KEY | Tak (jeśli groq) | - | Klucz API Groq |
| GROQ_MODEL | Nie | llama-3.1-8b-instant | Model Groq |
| GEMINI_API_KEY | Tak (jeśli gemini) | - | Klucz API Gemini |
| GEMINI_MODEL | Nie | gemini-3.1-flash-lite | Model Gemini |
| GEMINI_RPM_LIMIT | Nie | 10 | Limit zapytań na minutę dla Gemini |
| GROQ_RPM_LIMIT | Nie | 10 | Limit zapytań na minutę dla Groq |
| MY_LOCATION | Nie | Polska | Preferowana lokalizacja |
| URL_STRIP_PARAMS | Nie | utm_source,fbclid,... | Parametry URL do usunięcia |
| FREE_TIER_ONLY | Nie | true | Czy używać tylko darmowych modeli |
| MAX_OFFERS_PER_RUN | Nie | 20 | Maksymalna liczba ofert na przebieg |

## 5. Baza danych (jobs.db)
Tabela `jobs` zawiera wszystkie pobrane i ocenione oferty.
Tabela `risk_factors` zawiera binarne flagi ryzyka (9 sygnałów) oraz ogólny poziom ryzyka (`Niskie`, `Średnie`, `Wysokie`).

## 6. Integracje API
- **Adzuna**: Pobiera oferty na podstawie `BROAD_KEYWORDS`.
- **Groq**: Wykorzystuje `GroqRateLimiter` do zachowania limitów RPM i obsługuje nagłówki `Retry-After`.

## 7. Opis funkcji i modułów

### 7.1 Arkusze Excel
- **JobHunter_Dashboard.xlsx**:
  - `Aplikacje i Oferty`: Główna baza z ocenami AI.
  - `Dashboard i Analityka KPI`: Podsumowanie wizualne z formułami.
- **Personalizacja_CV.xlsx**:
  - `Baza_Ofert`: Lista ofert do przygotowania CV.
  - `Mapa_CV`: Fragmenty treści do personalizacji.

### 7.2 Kluczowe funkcje
- `check_status(...)`: Sprawdza, czy oferta jest nowa, czy wymaga aktualizacji.
- `insert_job(...)`: Zapisuje nową ofertę do bazy.
- `upsert_job(...)`: Aktualizuje istniejącą ofertę.
- `fetch_adzuna(...)`: Pobiera dane z Adzuna.
- `analyze_job(...)`: Wysyła prompt do AI i parsuje odpowiedź JSON.
- `export_to_excel(...)`: Przenosi dane z SQLite do Excela.

## 8. Automatyzacja (cron)
Harmonogram uruchomień (8:00 i 20:00):
```
0 8 * * * /home/debian/NEW_OpenToWork/NEW_OPENToWork/run_daily.sh
0 20 * * * /home/debian/NEW_OpenToWork/NEW_OPENToWork/run_daily.sh
```

## 9. Skrypty wspomagające
- `generate_report_html.py`: Tworzy `raport.html` z wykresami KPI i tabelą.
- `report.py`: Narzędzie CLI do generowania tekstowych podsumowań rankingu ofert.
- `scripts/benchmark_live.py`: Test integracyjny sprawdzający poprawność odpowiedzi JSON z API.

## 10. Rozwiązywanie problemów
- **Błąd 429**: System automatycznie czeka zgodnie z `Retry-After` lub limiterem RPM.
- **Mojibake**: Naprawione przez wymuszenie kodowania UTF-8 w fetcherach.
- **0 ofert**: Sprawdź `BROAD_KEYWORDS` w `config.py` lub status API Adzuna.
