# Stan na dzień: 14 sierpnia 2026, po wdrożeniu Risk Engine

## 1. Wprowadzenie
JobHunter to system automatyzacji procesów poszukiwania pracy, który pobiera oferty z portali (Adzuna, RemoteOK, Remotive), ocenia ich dopasowanie do profilu użytkownika za pomocą AI (Groq) i zapisuje w bazie SQLite oraz synchronizuje z arkuszem Excel (dashboard CRM).

## 2. Status implementacji

| Plik | Istnieje? | Ostatnia modyfikacja |
| :--- | :--- | :--- |
| config.py | Tak | 2026-08-13 |
| db.py | Tak | 2026-08-14 |
| fetchers.py | Tak | 2026-08-13 |
| scorer.py | Tak | 2026-08-13 |
| risk_scorer.py | Tak | 2026-08-14 |
| validator.py | Tak | 2026-08-12 |
| rate_limiter.py | Tak | 2026-08-13 |
| main.py | Tak | 2026-08-14 |
| report.py | Tak | 2026-08-12 |
| export_to_excel.py | Tak | 2026-08-14 |
| generate_report_html.py | Tak | 2026-08-14 |
| generate_dashboard_data.py | Tak | 2026-08-14 |
| run_daily.sh | Tak | 2026-08-14 |
| tests/test_offline.py | Tak | 2026-08-13 |
| requirements.txt | Tak | 2026-08-12 |

## 3. Architektura systemu
System działa w oparciu o cykl: 
Cron -> `run_daily.sh` (blokada `flock`) -> `main.py` (fetchers + scorer + risk_scorer + db) -> `export_to_excel.py` -> `generate_report_html.py` -> `generate_dashboard_data.py` -> `git commit`.

## 4. Konfiguracja (.env)
*Zmienne środowiskowe muszą zawierać klucze API dla Adzuna i Groq.*

## 5. Baza danych (jobs.db)
Tabela `jobs` zawiera wszystkie pobrane i ocenione oferty.
Nowe pola: `salary_min`, `salary_max`, `priority`, `next_action`, `next_action_date`.
Tabela `risk_factors` zawiera ocenę ryzyka (9 sygnałów, total_score, risk_level, risk_engine_version, risk_scored_at).
Tabela `applications` zarządza procesem aplikowania na oferty.
- `app_id` INTEGER PRIMARY KEY AUTOINCREMENT
- `job_id` INTEGER NOT NULL (FK to jobs.id)
- `profile_id` INTEGER NOT NULL (FK to master_career_profile.id)
- `status` TEXT DEFAULT 'DISCOVERED'
- `applied_at` TEXT
- `cv_version_id` INTEGER
- `notes` TEXT
- `created_at` TEXT
- `updated_at` TEXT
Tabela `tasks` zarządza zadaniami operacyjnymi dla aplikacji.
- `task_id` INTEGER PRIMARY KEY AUTOINCREMENT
- `job_id` INTEGER NOT NULL (FK to jobs.id)
- `application_id` INTEGER NOT NULL (FK to applications.app_id)
- `description` TEXT
- `due_date` TEXT
- `status` TEXT DEFAULT 'OPEN'
- `priority` TEXT DEFAULT 'MEDIUM'
- `created_at` TEXT
Tabela `master_career_profile` zawiera dane profilu użytkownika.
- Nowe pola: `linkedin_url`, `external_hr_id`, `external_profile_data`.

## 7. Opis funkcji i modułów (rozszerzenia)

### 7.3 Zarządzanie aplikacjami (`db.py`)
- `insert_application(...)`: Rejestruje nową aplikację.
- `list_applications(...)`: Pobiera listę aplikacji według statusu.

### 7.4 Silnik zadań (`task_engine.py`)
- `generate_next_actions(...)`: Generuje listę zadań na podstawie statusu aplikacji.

### 7.5 Zarządzanie zadaniami (`db.py`)
- `insert_task(...)`: Tworzy nowe zadanie.
- `list_open_tasks(...)`: Pobiera otwarte zadania.
- `complete_task(...)`: Oznacza zadanie jako wykonane.

### 7.6 Biblioteka treści (`content_library.py`)
- `content_library`: Przechowuje zbiór osiągnięć i kluczowych informacji kandydata (pobieranych z dokumentów CV).
- Status `APPROVED` oznacza gotowość treści do użycia w CV/listach.

### 7.7 Fabryka CV (`cv_factory.py`)
- `cv_versions`: Przechowuje wygenerowane wersje CV w formacie JSON, powiązane z profilem kandydata.
- `content_json`: Przechowuje pełną treść CV (headline, summary, achievements) w formacie JSON.

## 6. Integracje API
- **Adzuna**: Pobiera oferty na podstawie `BROAD_KEYWORDS`.
- **Groq**: Wykorzystuje `GroqRateLimiter` do zachowania limitów RPM.

## 7. Opis funkcji i modułów

### 7.1 Risk Engine (`risk_scorer.py`)
Moduł analizujący ofertę pod kątem ryzyka (fake oferty, oszustwa).
Poziomy ryzyka: Niskie (0-3), Średnie (4-8), Wysokie (9+).

### 7.1.1 Master Career Profile
- `master_career_profile`: Przechowuje dane profilu użytkownika.
- Nowe pola: `linkedin_url`, `external_hr_id`, `external_profile_data`.
- `update_external_profile_data(...)`: Aktualizuje dane integracji zewnętrznych (szczegóły w [integrations_notes.md](integrations_notes.md)).

### 7.2 Kluczowe funkcje
- `score_risk(...)`: Analizuje ofertę pod kątem ryzyka.
- `upsert_risk_factors(...)`: Zapisuje ocenę ryzyka w bazie.
- `generate_dashboard_data.py`: Generuje dane dla dashboardu HTML.

## 8. Automatyzacja (cron)
Harmonogram uruchomień (8:00 i 20:00):
```
0 8 * * * /home/debian/NEW_OpenToWork/NEW_OPENToWork/run_daily.sh
0 20 * * * /home/debian/NEW_OpenToWork/NEW_OPENToWork/run_daily.sh
```

## 9. Skrypty wspomagające
- `generate_report_html.py`: Tworzy `raport.html`.
- `generate_dashboard_data.py`: Tworzy `dashboard_data.json` dla dashboardu interaktywnego.
