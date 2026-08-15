# CODEX AUDIT CONFIGURATION

## 1. Cel audytu
Przeprowadzenie pełnego audytu bezpieczeństwa, spójności i poprawności implementacji systemu JobHunter Career OS.

## 2. Zakres
- Katalogi do analizy: `/home/debian/NEW_OpenToWork/NEW_OPENToWork/`
- Wykluczenia: venv, .git, archiwum, backup, __pycache__, .pytest_cache, Obrazy, dokumenty_cv, ver. 1.0

## 3. Kluczowe pliki do sprawdzenia
Wszystkie: .py, .sh, .md, .json, .env.example, .xlsx, .db.

## 4. Metodyka
- Inwentaryzacja plików i struktury.
- Statyczna analiza kodu (sprawdzenie składni, importów, bezpieczeństwa).
- Analiza bazy danych (read-only): schema, relacje, spójność.
- Testy: `pytest` w środowisku testowym.
- Weryfikacja automatyzacji (skrypty powłoki).

## 5. Wymagania bezpieczeństwa
- **TRYB TYLKO DO ODCZYTU:** Zabrania się jakiejkolwiek modyfikacji kodu, .env, bazy danych lub skryptów.
- **BRAK PRODUKCJI:** Zabrania się uruchamiania `main.py`, `run_daily.sh`, cron-a lub jakichkolwiek procesów modyfikujących system.
- **BRAK GIT:** Zabrania się wykonywania `git commit` lub `git push`.
- **BRAK SEKRETÓW:** W raporcie należy redactować wszelkie klucze API lub dane wrażliwe.

## 6. Format raportu końcowego
- Tabela zinwentaryzowanych plików (ścieżka, rozmiar, status).
- Wyniki analizy statycznej kodu.
- Raport z audytu bazy danych (tabele, rekordy, spójność).
- Wyniki testów (pytest).
- Lista wykrytych konfliktów [CONFLICT] i luk [GAP].
- Potwierdzenie przestrzegania zasad bezpieczeństwa.
