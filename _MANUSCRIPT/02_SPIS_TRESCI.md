# 02. SPIS TREŚCI

## I. Przedmowa Wykonawcza (Executive Summary)
- 1.1. Przeznaczenie i zakres monografii
- 1.2. Architektura wysokopoziomowa: Career OS MVP
- 1.3. Jak korzystać z tego podręcznika

## II. Rozdziały Główne (Analiza Systemu)
- 2.1. Pipeline Przetwarzania Ofert (Job Discovery)
  - 2.1.1. Scrapery i Fetchery (fetchers.py, config.py)
  - 2.1.2. Logika walidacji i deduplikacji (db.py, main.py)
- 2.2. Silnik Analityczny (Match & Risk)
  - 2.2.1. Match Scoring (scorer.py, validator.py)
  - 2.2.2. Risk Engine (risk_scorer.py)
- 2.3. Warstwa Danych i Model Domenowy (jobs.db)
  - 2.3.1. Schemat tabel (jobs, risk_factors, applications, tasks)
  - 2.3.2. Zarządzanie profilem kariery (master_career_profile)

## III. Podsystemy Operacyjne
- 3.1. Fabryka CV (cv_factory.py, cv_versions)
- 3.2. Biblioteka Treści (content_library.py)
- 3.3. Silnik Zadań i Next Action (task_engine.py, tasks)
- 3.4. Analytics i Funnel Metrics (db.py, generate_dashboard_data.py)

## IV. Automatyzacja i Raportowanie
- 4.1. Pipeline Produkcyjny (run_daily.sh, cron)
- 4.2. Generowanie Dashboardów (raport.html, dashboard_data.json)
- 4.3. Wskaźniki KPI i monitorowanie

## V. Audyt i Rozwój
- 5.1. Audyt bezpieczeństwa i długu technologicznego
- 5.2. Backlog zadań wdrożeniowych (Codex)
- 5.3. Możliwości rozwojowe (Phase 2-4)

## VI. Sekcje Dodatkowe
- 6.1. Podsumowanie i Rekomendacje
- 6.2. Indeks Haseł i Pojęć
- 6.3. Słowniczek Skrótów

## VII. Notatki Czytelnika
- 7.1. Miejsce na refleksje i notatki
