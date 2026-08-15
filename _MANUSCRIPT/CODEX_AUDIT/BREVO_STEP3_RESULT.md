# Audit Kroku 3: Automatyzacja statusu aplikacji

## Zmienione pliki
- `application_workflow.py` (utworzony)
- `tests/test_application_workflow.py` (utworzony)

## Uruchomione testy
- `tests/test_application_workflow.py` (4 testy)

## Wyniki
- Wszystkie 4 testy zakończyły się sukcesem (PASSED).

## Pozostałe ryzyka
- Brak pełnej integracji z systemem zarządzania dokumentami CV (zapisywanie CV tylko jako placeholder lub brak implementacji, jeśli CV nie było w folderze).
- Używanie `db.execute_query` dla operacji UPDATE (wymaga ostrożności przy SQL).
