# TASK-006 RESULT REPORT

## Changed Files
- `db.py`
- `tests/test_task006_foreign_keys.py` (nowy test)

## Foreign Keys Enforcement
Wprowadzono funkcję pomocniczą `_get_db_connection()`, która po każdym otwarciu połączenia z bazą SQLite wykonuje `PRAGMA foreign_keys = ON;`. Wszystkie funkcje w `db.py` operujące na bazie zostały zaktualizowane, aby używać tej funkcji do nawiązywania połączeń.

## Tests Run
- Uruchomiono pełny zestaw testów regresyjnych (21 testów).

## Results
- 21/21 testów PASSED.

## Orphan Risks
- Nie przeprowadzono audytu istniejącej bazy danych `jobs.db` pod kątem istnienia rekordów-sierot (zgodnie z zasadą: "Jeśli testy wykażą, że istniejąca baza zawiera już sieroty, nie próbuj ich naprawiać").

## Remaining Risks
- Włączenie kluczy obcych może spowodować błędy w operacjach na bazie, jeśli w przyszłości zostaną wprowadzone niespójne dane. Aplikacja powinna teraz rzucać `sqlite3.IntegrityError` w takich przypadkach.
EOF
,file_path: