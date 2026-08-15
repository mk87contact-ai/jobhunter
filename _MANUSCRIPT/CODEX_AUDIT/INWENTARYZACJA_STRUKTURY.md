# Inwentaryzacja struktury katalogów i plików

## 1. Inwentaryzacja
- **Liczba plików:** 215 (zgodnie z logiem `wc -l /tmp/inwentaryzacja_files.txt`)
- **Struktura:** Projekt posiada główny katalog `/home/debian/NEW_OpenToWork` oraz podkatalog `/home/debian/NEW_OpenToWork/NEW_OPENToWork` zawierający właściwe źródła aplikacji. Istnieją liczne katalogi pomocnicze (`docs`, `_MANUSCRIPT`, `tests`, `archiwum`, `backup`, `dokumenty_cv`, `Obrazy`, `venv`).

## 2. Anomalie
- **Pliki tymczasowe:** Wykryto liczne pliki `*.log`, `*.db-wal`, `*.db-shm` poza katalogami tymczasowymi.
- **Puste pliki:** Wykryto puste pliki w `tests/` oraz w katalogach backupów/zapasowych baz.
- **Duże pliki:** Nie wykryto plików większych niż 10MB (poza bazami danych, które są w okolicach kilku MB).
- **Wykonywalne:** `run_daily.sh` i `backup_procedure.py` posiadają flagę wykonywalności.

## 3. Pliki w złych lokalizacjach
- Pliki baz danych (`*.db`) oraz logi (`*.log`) znajdują się w katalogu głównym projektu oraz w podkatalogach zamiast w dedykowanych folderach (np. `data/` lub `logs/`).
- Bazy backupowe znajdują się bezpośrednio w `NEW_OPENToWork/`.

## 4. Duplikaty nazw
- Wykryto liczne duplikaty plików (np. `db.py`, `config.py`) pomiędzy `NEW_OPENToWork/` a `NEW_OPENToWork/ver. 1.0/`.
- Liczne pliki tymczasowe (pyc, logi) w różnych katalogach.

## 5. Spójność z .gitignore
- `.gitignore` jest poprawny, ale nie wszystkie pliki nim objęte są faktycznie ignorowane przez system operacyjny lub procesy aplikacji (np. `jobs.db`, pliki `*.log` pojawiają się w repozytorium mimo ignorowania).

## 6. Rekomendacje porządkowe
- **Konsolidacja logów:** Przenieść wszystkie pliki `*.log` do dedykowanego katalogu `logs/`.
- **Zarządzanie bazami:** Przenieść wszystkie pliki `*.db`, `*.db-wal`, `*.db-shm` do katalogu `data/`.
- **Porządki:** Usunąć niepotrzebne backupy baz danych z głównego katalogu (`jobs_backup_...`).
- **Weryfikacja .gitignore:** Upewnić się, że pliki baz danych nie są śledzone przez git (`git rm --cached ...`).
