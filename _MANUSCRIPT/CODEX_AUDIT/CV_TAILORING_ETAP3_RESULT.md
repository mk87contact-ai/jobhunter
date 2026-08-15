# Implementacja Modułu: CV Tailoring Engine (Etap 3)

## Zmiany w plikach
- `cv_tailoring.py`:
  - Zaimplementowano funkcję `match_profile_to_job(profile_id: int, job_id: int) -> list[dict]`.
  - Funkcja pobiera profil z `master_career_profile` oraz wymagania z `analyze_job_requirements`.
  - Zastosowano prostą heurystykę dopasowania tekstowego (SILNY, CZĘŚCIOWY, BRAK) bazującą na polach profilu (`skills`, `summary`, `achievements`).

## Testy
- Dodano testy jednostkowe `tests/test_cv_tailoring_match.py`.
- Uruchomiono testy (2/2 zakończone sukcesem).

## Pozostałe ryzyka
- Heurystyka dopasowania jest bardzo prosta (case-insensitive substring matching) i może generować false positives.
- Wymagana jest dalsza implementacja kolejnych funkcji kontraktu (`generate_tailored_cv`, `generate_cover_letter`, itd.).
