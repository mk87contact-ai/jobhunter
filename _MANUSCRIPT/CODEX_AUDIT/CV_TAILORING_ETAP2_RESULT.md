# Implementacja Modułu: CV Tailoring Engine (Etap 2)

## Zmiany w plikach
- `cv_tailoring.py`:
  - Zaimplementowano funkcję `analyze_job_requirements(job_id: int) -> dict`.
  - Funkcja wykorzystuje bazę `jobs` oraz prostą heurystykę opartą na słowach kluczowych do ekstrakcji wymagań, poziomu doświadczenia (`seniority`), typu zatrudnienia i trybu pracy.

## Testy
- Dodano testy jednostkowe `tests/test_cv_tailoring_analyze.py`.
- Uruchomiono testy (2/2 zakończone sukcesem).

## Pozostałe ryzyka
- Heurystyka ekstrakcji (regex) jest bardzo prosta i może nie radzić sobie ze skomplikowanymi opisami ofert.
- Wymagana jest dalsza implementacja kolejnych funkcji kontraktu (`match_profile_to_job`, `generate_tailored_cv`, itd.).
