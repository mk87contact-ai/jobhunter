# Analiza TASK-007: Atomowość i spójność codziennego pipeline

## 1. Obecny przepływ (Current Flow)
Skrypt `run_daily.sh` koordynuje szereg operacji:
1.  **Main Pipeline**: `main.py` (aktualizacja bazy danych).
2.  **Artefakty**: 
    - `export_to_excel.py` (zapis bezpośredni do `JobHunter_Dashboard.xlsx`)
    - `generate_report_html.py` (zapis bezpośredni do `raport.html`)
    - `generate_dashboard_data.py` (zapis bezpośredni do `dashboard_data.json`)
3.  **Zatwierdzenie**: Git commit (tylko w przypadku powodzenia wszystkich kroków).

## 2. Punkty awarii (Failure Points)
- Każde z wywołań skryptów (`main.py`, `export_to_excel.py`, `generate_report_html.py`, `generate_dashboard_data.py`) może zwrócić niezerowy kod błędu, co przerywa `run_daily.sh`.
- Brak zabezpieczeń przed awarią podczas operacji zapisu plików (brak stagingu).

## 3. Scenariusze częściowych awarii (Partial-Failure Scenarios)
- **Awaria po `main.py`**: Baza danych zaktualizowana, ale Excel, HTML i Dashboard pozostają w stanie sprzed uruchomienia.
- **Awaria po `export_to_excel.py`**: Baza i Excel zaktualizowane, ale HTML i Dashboard nie.
- **Awaria po `generate_report_html.py`**: Baza, Excel i HTML zaktualizowane, ale Dashboard nie.
- **Wniosek**: System pozostaje w stanie niekonsystentnym względem danych w bazie danych.

## 4. Rekomendacja minimalnej poprawki (Minimal Fix Recommendation)
- **Staging Artefaktów**: Zapisywanie plików do tymczasowych lokalizacji (np. `plik.tmp`), a następnie ich atomowe przeniesienie (`mv`) do docelowej lokalizacji *po* zakończeniu generowania każdego pliku.
- **Manifest Wykonania**: Wprowadzenie pliku manifestu (checkpointu), który przechowuje status wykonania (np. `RUN_SUCCESS_YYYY-MM-DD`). Git powinien zatwierdzać artefakty tylko, jeśli manifest wskazuje na pełny sukces.
- **Obsługa błędów**: W przypadku awarii po `main.py`, można rozważyć wycofanie zmian (rollback) lub jawne oznaczenie stanu jako niepełny.

## 5. Pliki wymagające zmian (Files Likely to Change)
- `run_daily.sh` (logika stagingu i weryfikacji)
- `export_to_excel.py`, `generate_report_html.py`, `generate_dashboard_data.py` (zmiana sposobu zapisu plików na tymczasowy staging)
