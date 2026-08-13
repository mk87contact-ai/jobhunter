# Stan na dzień: 13 sierpnia 2026, na podstawie commitu: 9685c58

## 1. Wprowadzenie
JobHunter to system automatyzacji procesów poszukiwania pracy, który pobiera oferty z portali (Adzuna, RemoteOK, Remotive), ocenia ich dopasowanie do profilu użytkownika za pomocą AI (Groq) i zapisuje w bazie SQLite oraz synchronizuje z arkuszem Excel (dashboard CRM).

## 2. Status implementacji

| Plik | Istnieje? | Ostatnia modyfikacja |
| :--- | :--- | :--- |
| config.py | Tak | 2026-08-13 |
| db.py | Tak | 2026-08-13 |
| fetchers.py | Tak | 2026-08-13 |
| scorer.py | Tak | 2026-08-13 |
| validator.py | Tak | 2026-08-13 |
| rate_limiter.py | Tak | 2026-08-13 |
| main.py | Tak | 2026-08-13 |
| report.py | Tak | 2026-08-13 |
| export_to_excel.py | Tak | 2026-08-13 |
| run_daily.sh | Tak | 2026-08-13 |
| tests/test_offline.py | Tak | 2026-08-13 |
| scripts/benchmark_live.py | Tak | 2026-08-13 |
| requirements.txt | Tak | 2026-08-13 |
| .env.example | Tak | 2026-08-13 |
| .gitignore | Tak | 2026-08-13 |
| Personalizacja_CV.xlsx | Tak | 2026-08-13 |
| JobHunter_CRM_Dashboard(2).xlsx | Tak | 2026-08-13 |

## 3. Architektura systemu
System działa w oparciu o cykl: 
Cron -> `run_daily.sh` (blokada `flock`) -> `main.py` (fetchers + scorer + db) -> `export_to_excel.py` -> `git commit`.

## 4. Konfiguracja (.env)
*Zmienne środowiskowe pobierane z pliku `.env` (przykład w `.env.example`):*
- `ADZUNA_APP_ID`, `ADZUNA_APP_KEY`, `ADZUNA_COUNTRY`
- `GEMINI_API_KEY`, `GEMINI_MODEL`, `GEMINI_RPM_LIMIT`
- `GROQ_API_KEY`, `GROQ_MODEL`, `GROQ_RPM_LIMIT`
- `MY_LOCATION`, `MAX_OFFERS_PER_RUN`

## 5. Baza danych (jobs.db)
Tabela `jobs` zawiera:
- `id` (PK, AUTOINCREMENT)
- `source`, `title`, `company`, `location`, `description`
- `url` (UNIQUE), `normalized_url`
- `date_added`, `content_hash`
- `score`, `classification`, `confidence`, `score_reason`
- `ats_keywords`, `company_report`, `company_confidence`, `key_factors`
- `applied` (DEFAULT 0), `analysis_version`, `created_at`
Indeksy: `idx_content_hash`, `idx_normalized_url`.

Tabela `risk_factors` zawiera:
- `job_id` (PK, FOREIGN KEY `jobs.id`)
- `signal_1`...`signal_9` (BINARNE: 0/1)
- `total_score` (INTEGER), `risk_level` (TEXT: 'Niskie'|'Średnie'|'Wysokie')

## 6. Integracje API
- **Adzuna**: Używa `BROAD_KEYWORDS` (stała w `config.py`).
- **Groq**: Obsługuje limity przez `GroqRateLimiter` i `Retry-After`.

## 7. Automatyzacja (cron)
System uruchamiany dwa razy dziennie (08:00, 20:00) przez `/home/debian/NEW_OpenToWork/NEW_OPENToWork/run_daily.sh`.

## 8. Skrypty wspomagające
- `export_to_excel.py`: Synchronizacja bazy z `JobHunter_CRM_Dashboard(2).xlsx`.
- `generate_report_html.py`: Generuje interaktywny raport `raport.html` w katalogu głównym.

## 9. Planowane / niezaimplementowane
- Brak. System jest obecnie w pełni funkcjonalny w zakresie zdefiniowanym przez projekt.
