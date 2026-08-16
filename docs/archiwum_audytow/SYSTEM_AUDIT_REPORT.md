# SYSTEM_AUDIT_REPORT — JobHunter

Wygenerowano: 2026-08-14T03:52:55

Skanowany katalog: `/home/debian/NEW_OpenToWork/NEW_OPENToWork`


> Ten raport jest wygenerowany automatycznie na podstawie stanu plików
> na dysku. Nie interpretuje intencji ani planów — pokazuje wyłącznie fakty:
> co istnieje, co jest puste, czego brakuje.


## 1. Inwentaryzacja plików

- Pliki Python: **26**
- Pliki Excel: **5**
- Bazy SQLite: **3**
- Pliki Markdown (dokumentacja/plany): **7**
- Pliki HTML (raporty/dashboardy): **1**


## 2. Moduły Python — funkcje, klasy, zależności lokalne

### `analyze_cvs_groq.py`
- Funkcje: extract_text, call_groq
- Klasy: _brak_
- Zależy lokalnie od: config

### `backup_procedure.py`
- Funkcje: get_git_info, get_db_stats, run_integrity_check, calculate_sha256, backup_procedure
- Klasy: _brak_
- Zależy lokalnie od: _brak_

### `config.py`
- Funkcje: _brak_
- Klasy: _brak_
- Zależy lokalnie od: _brak_

### `create_excel.py`
- Funkcje: create_excel_workbook
- Klasy: _brak_
- Zależy lokalnie od: _brak_

### `db.py`
- Funkcje: _normalize_url, _compute_hash, init_db, upsert_risk_factors, get_risk_factors, check_status, insert_job, upsert_job, get_new_jobs
- Klasy: _brak_
- Zależy lokalnie od: config

### `export_to_excel.py`
- Funkcje: export_jobs_to_excel
- Klasy: _brak_
- Zależy lokalnie od: _brak_

### `extract_cvs.py`
- Funkcje: extract_text_from_pdf, extract_text_from_docx, analyze_cvs
- Klasy: _brak_
- Zależy lokalnie od: _brak_

### `fetchers.py`
- Funkcje: _parse_retry_after, _location_excluded, _location_acceptable, _matches_keywords, fetch_adzuna, fetch_remoteok, fetch_remotive, fetch_all
- Klasy: _brak_
- Zależy lokalnie od: config

### `generate_report_html.py`
- Funkcje: generate_report
- Klasy: _brak_
- Zależy lokalnie od: _brak_

### `jobhunter_system_audit.py`
- Funkcje: find_files, analyze_python_file, build_dependency_graph, inspect_sqlite, inspect_excel, readiness_verdict, main
- Klasy: _brak_
- Zależy lokalnie od: _brak_

### `main.py`
- Funkcje: send_notification, acquire_lock, sigint_handler, main, __init__, consume
- Klasy: TokenBucket
- Zależy lokalnie od: config, db, fetchers, scorer, validator

### `pitail-cockpit.py`
- Funkcje: action_kill_switch, action_net_restart, action_iptables_reset, action_show_ip, main, __init__, _loop_metrics, _collect_metrics, _loop_network, _collect_network, _collect_timeline, stop, snapshot, __init__, _bar, _label, _hline, _vline, _panel, draw_header, draw_metrics, draw_network, draw_processes, draw_timeline, draw_buttons, draw_statusbar, flash_button, load_font
- Klasy: SystemData, Renderer
- Zależy lokalnie od: _brak_

### `rate_limiter.py`
- Funkcje: __init__, wait_if_needed
- Klasy: GroqRateLimiter
- Zależy lokalnie od: _brak_

### `report.py`
- Funkcje: generate_report
- Klasy: _brak_
- Zależy lokalnie od: db

### `scorer.py`
- Funkcje: _parse_retry_after, fallback_analysis, _extract_json, analyze_job
- Klasy: _brak_
- Zależy lokalnie od: config, rate_limiter, validator

### `scripts/benchmark_live.py`
- Funkcje: main
- Klasy: _brak_
- Zależy lokalnie od: scorer, validator

### `setup_jobhunter_sheet.py`
- Funkcje: setup_dashboard
- Klasy: _brak_
- Zależy lokalnie od: _brak_

### `tests/test_offline.py`
- Funkcje: test_normalize_url_removes_utm, test_normalize_url_preserves_path, test_compute_hash_is_stable, test_compute_hash_differs_for_diff_content, test_classify_score, test_validate_correct_data, test_validate_missing_key, test_fallback_analysis, test_rate_limiter_waits
- Klasy: _brak_
- Zależy lokalnie od: db, rate_limiter, validator

### `update_excel.py`
- Funkcje: update_workbook
- Klasy: _brak_
- Zależy lokalnie od: _brak_

### `validator.py`
- Funkcje: validate_analysis, fallback_analysis, classify_score
- Klasy: _brak_
- Zależy lokalnie od: _brak_

### `ver. 1.0/config.py`
- Funkcje: validate_config
- Klasy: _brak_
- Zależy lokalnie od: _brak_

### `ver. 1.0/db.py`
- Funkcje: get_conn, _normalize, content_hash, init_db, check_status, is_duplicate, _common_fields, insert_job, upsert_job, get_new_jobs
- Klasy: _brak_
- Zależy lokalnie od: _brak_

### `ver. 1.0/main.py`
- Funkcje: log, send_notification, main
- Klasy: _brak_
- Zależy lokalnie od: config, db, fetchers, scorer, validator

### `ver. 1.0/report.py`
- Funkcje: _safe_json, generate_report
- Klasy: _brak_
- Zależy lokalnie od: db

### `ver. 1.0/scorer.py`
- Funkcje: _extract_json, verify_model, analyze_job
- Klasy: _brak_
- Zależy lokalnie od: config

### `ver. 1.0/validator.py`
- Funkcje: validate_analysis, fallback_analysis, classify_score
- Klasy: _brak_
- Zależy lokalnie od: _brak_


## 3. Zgodność z oczekiwaną architekturą modułów

- **main.py** — Punkt wejścia / orkiestracja procesu → ✅ ISTNIEJE
- **fetchers.py** — Pobieranie ofert pracy → ✅ ISTNIEJE
- **scorer.py** — Silnik scoringowy (Job Match / Persona Multiplier / Market / Career Value + Veto) → ✅ ISTNIEJE
- **config.py** — Konfiguracja wag i progów, w tym self-tuning wag person → ✅ ISTNIEJE
- **personal_brand.py** — Generator treści + Quality Gate (FAZA F) → ❌ BRAK
- **generate_report_html.py** — Generator raportu/dashboardu HTML (Command Center) → ✅ ISTNIEJE


## 4. Bazy danych SQLite

### `/home/debian/NEW_OpenToWork/NEW_OPENToWork/jobs.db`
- **jobs** — 21 kolumn, brak FK, wierszy: 96
- **risk_factors** — 12 kolumn, 1 FK, wierszy: 0

### `/home/debian/NEW_OpenToWork/NEW_OPENToWork/backup/20260814_030550/recovery_test.db`
- **jobs** — 21 kolumn, brak FK, wierszy: 89
- **risk_factors** — 12 kolumn, 1 FK, wierszy: 0

### `/home/debian/NEW_OpenToWork/NEW_OPENToWork/backup/20260814_030550/jobs.db`
- **jobs** — 21 kolumn, brak FK, wierszy: 89
- **risk_factors** — 12 kolumn, 1 FK, wierszy: 0


## 5. Zgodność schematu bazy z architekturą docelową

### Tabele rdzenia (`Wizerunki`, `Bloki_Sukcesu` itd.)

- **Wizerunki** ❌ BRAK — Cztery persony zawodowe z wagami — rdzeń systemu scoringowego
- **Bloki_Sukcesu** ❌ BRAK — Atomowe bloki sukcesu STAR — bez nich Fabryka Dokumentów nie ma treści
- **Kompetencje** ❌ BRAK — Słownik kompetencji do dopasowania ofert
- **Powiazania_Kompetencji** ❌ BRAK — Powiązania blok↔kompetencja z dowodem biegłości
- **Skarbiec_Dowodow** ❌ BRAK — Pliki/linki dowodowe do bloków sukcesu
- **Siec_Kontaktow** ❌ BRAK — Baza kontaktów networkingowych
- **Aplikacje** ❌ BRAK — Śledzenie wysłanych aplikacji i statusów

### Tabele FAZY F (Personal Brand Engine)

- ❌ `achievement_blocks`
- ❌ `achievement_portfolio_versions`
- ❌ `achievement_portfolios`
- ❌ `content_library`
- ❌ `content_tags`
- ❌ `master_career_profile`
- ❌ `network_contacts`
- ❌ `network_interactions`
- ❌ `network_opportunities`
- ❌ `personal_brand_metrics`
- ❌ `profile_gap_analysis`
- ❌ `profile_recommendations`
- ❌ `publication_schedule`
- ❌ `publication_versions`
- ❌ `publications`


## 6. Pliki Excel — struktura arkuszy

### `/home/debian/NEW_OpenToWork/NEW_OPENToWork/JobHunter_Dashboard.xlsx`
- **Arkusz „Aplikacje i Oferty”** — kolumny: 11, wiersze danych: 96
  - Nagłówki: ID, Data Aplikacji, Tytuł Stanowiska, Nazwa Firmy, Lokalizacja, Dział/Technologia, Stawka (PLN), Dopasowanie CV (%), Status Aplikacji, Link, Uwagi
- **Arkusz „Dashboard i Analityka KPI”** — kolumny: 2, wiersze danych: 2
  - Nagłówki: Metryka, Wartość
- **Arkusz „Statystyki Systemu”** — kolumny: 2, wiersze danych: 0
  - Nagłówki: Metryka, Wartość
- **Arkusz „Konfiguracja”** — kolumny: 2, wiersze danych: 0
  - Nagłówki: Typ, Wartość

### `/home/debian/NEW_OpenToWork/NEW_OPENToWork/Personalizacja_CV.xlsx`
- **Arkusz „Baza_Ofert”** — kolumny: 10, wiersze danych: 80
  - Nagłówki: ID, Data dodania, Tytuł oferty, Firma, Lokalizacja, Link, Status, Dopasowane CV, Kluczowe słowa ATS, Notatki
- **Arkusz „Słowa_Kluczowe_ATS”** — kolumny: 5, wiersze danych: 19
  - Nagłówki: Kategoria, Słowo kluczowe, Synonimy, Sekcja CV, Przykład użycia
- **Arkusz „Mapa_CV”** — kolumny: 5, wiersze danych: 4
  - Nagłówki: CV, Numer sekcji, Nazwa sekcji, Opis zawartości, Przykładowe frazy
- **Arkusz „Personalizacja”** — kolumny: 5, wiersze danych: 0
  - Nagłówki: Sekcja CV, Sugerowana treść, Wymagane słowa ATS, Czy użyć?, Finalna treść do wklejenia
- **Arkusz „KPI”** — kolumny: 2, wiersze danych: 1
  - Nagłówki: Wskaźnik, Wartość

### `/home/debian/NEW_OpenToWork/NEW_OPENToWork/archiwum/JobHunter_CRM_Dashboard(2).xlsx`
- **Arkusz „Baza_Aplikacji”** — kolumny: 19, wiersze danych: 209
  - Nagłówki: ID, Data aplikacji, Firma, Stanowisko, Branża, Źródło, Etap, Data zmiany etapu, Następne działanie, Termin działania, Widełki płacowe, Link do oferty, Notatki, Dni od aplikacji, Dni bez zmiany etapu, Wymaga follow-up?, Duplikat (Firma+Stanowisko)?, Już aplikowałeś do tej firmy?, Ryzyko fake (z Weryfikacja_Ofert)
- **Arkusz „Weryfikacja_Ofert”** — kolumny: 15, wiersze danych: 103
  - Nagłówki: Weryfikacja wiarygodności oferty — wykrywanie fake rekrutacji
- **Arkusz „Dashboard_BI”** — kolumny: 6, wiersze danych: 48
  - Nagłówki: JobHunter — Dashboard rekrutacyjny
- **Arkusz „KPI”** — kolumny: 2, wiersze danych: 16
  - Nagłówki: KPI — Skuteczność procesu rekrutacyjnego

### `/home/debian/NEW_OpenToWork/NEW_OPENToWork/archiwum/Personalizacja_CV_backup.xlsx`
- **Arkusz „Baza_Ofert”** — kolumny: 10, wiersze danych: 0
  - Nagłówki: ID, Data dodania, Tytuł oferty, Firma, Lokalizacja, Link, Status, Dopasowane CV, Kluczowe słowa ATS, Notatki
- **Arkusz „Słowa_Kluczowe_ATS”** — kolumny: 5, wiersze danych: 19
  - Nagłówki: Kategoria, Słowo kluczowe, Synonimy, Sekcja CV, Przykład użycia
- **Arkusz „Mapa_CV”** — kolumny: 5, wiersze danych: 4
  - Nagłówki: CV, Numer sekcji, Nazwa sekcji, Opis zawartości, Przykładowe frazy
- **Arkusz „Personalizacja”** — kolumny: 5, wiersze danych: 0
  - Nagłówki: Sekcja CV, Sugerowana treść, Wymagane słowa ATS, Czy użyć?, Finalna treść do wklejenia
- **Arkusz „KPI”** — kolumny: 2, wiersze danych: 1
  - Nagłówki: Wskaźnik, Wartość

### `/home/debian/NEW_OpenToWork/NEW_OPENToWork/archiwum/JobHunter_CRM_Dashboard(1).xlsx`
- **Arkusz „Baza_Aplikacji”** — kolumny: 19, wiersze danych: 209
  - Nagłówki: ID, Data aplikacji, Firma, Stanowisko, Branża, Źródło, Etap, Data zmiany etapu, Następne działanie, Termin działania, Widełki płacowe, Link do oferty, Notatki, Dni od aplikacji, Dni bez zmiany etapu, Wymaga follow-up?, Duplikat (Firma+Stanowisko)?, Już aplikowałeś do tej firmy?, Ryzyko fake (z Weryfikacja_Ofert)
- **Arkusz „Weryfikacja_Ofert”** — kolumny: 15, wiersze danych: 103
  - Nagłówki: Weryfikacja wiarygodności oferty — wykrywanie fake rekrutacji
- **Arkusz „Dashboard_BI”** — kolumny: 6, wiersze danych: 48
  - Nagłówki: JobHunter — Dashboard rekrutacyjny
- **Arkusz „KPI”** — kolumny: 2, wiersze danych: 16
  - Nagłówki: KPI — Skuteczność procesu rekrutacyjnego


## 7. Krytyczne braki blokujące realne użycie systemu

- 🔴 Brak tabeli `Wizerunki` (Cztery persony zawodowe z wagami — rdzeń systemu scoringowego) w żadnej znalezionej bazie SQLite.
- 🔴 Brak tabeli `Bloki_Sukcesu` (Atomowe bloki sukcesu STAR — bez nich Fabryka Dokumentów nie ma treści) w żadnej znalezionej bazie SQLite.
- 🔴 Brak tabeli `Kompetencje` (Słownik kompetencji do dopasowania ofert) w żadnej znalezionej bazie SQLite.
- 🔴 Brak tabeli `Powiazania_Kompetencji` (Powiązania blok↔kompetencja z dowodem biegłości) w żadnej znalezionej bazie SQLite.
- 🔴 Brak tabeli `Skarbiec_Dowodow` (Pliki/linki dowodowe do bloków sukcesu) w żadnej znalezionej bazie SQLite.
- 🔴 Brak tabeli `Siec_Kontaktow` (Baza kontaktów networkingowych) w żadnej znalezionej bazie SQLite.
- 🔴 Brak tabeli `Aplikacje` (Śledzenie wysłanych aplikacji i statusów) w żadnej znalezionej bazie SQLite.
- 🔴 Brak pliku `personal_brand.py` (Generator treści + Quality Gate (FAZA F)).


## 8. Ostrzeżenia (nie blokują, ale wymagają uwagi)

_Brak ostrzeżeń._


## 9. Werdykt gotowości

**System NIE jest gotowy do samodzielnego, wiarygodnego prowadzenia
aktywnego poszukiwania pracy.** Wykryto 8 krytyczny(ch) brak(ów)
wymienionych w sekcji 7. Struktura (schemat, moduły) może istnieć,
ale bez danych w tabelach rdzenia (Bloki_Sukcesu, Wizerunki, Kompetencje)
silnik scoringowy i Fabryka Dokumentów nie mają na czym pracować.
