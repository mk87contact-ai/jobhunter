# Automatyzacja folderów aplikacyjnych

## Struktura katalogów
Aplikacje przechowywane są w `applications/`. Dla każdej aplikacji tworzony jest folder: `jobid_applicationid`.
Struktura wewnątrz:
- `CV/`
- `CoverLetters/`
- `InterviewPrep/`
- `Onboarding/`
- `Correspondence/`
- `metadata.json`

## Jak działa automatyzacja
1. `application_folders.ensure_application_folder(job_id, application_id)`: Tworzy strukturę folderów i inicjalizuje `metadata.json`, jeśli nie istnieją.
2. `application_workflow.update_application_status(application_id, new_status)`: Aktualizuje status, tworzy niezbędne pliki (np. `InterviewPrep.md` dla statusu `SCREENING`) i aktualizuje `metadata.json`.

## Jak ręcznie dodać dokument
Użyj funkcji `application_folders.save_document(application_id, category, filename, content)`.
Kategorie: `CV`, `CoverLetter`, `InterviewPrep`, `Onboarding`, `Correspondence`.
