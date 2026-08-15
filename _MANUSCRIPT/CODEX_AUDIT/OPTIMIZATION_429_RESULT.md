# Optymalizacja 429 Error Handling (Groq)

## Zmiany w plikach
- `scorer.py`:
  - Zmodyfikowano `fallback_analysis`, aby akceptował parametr `is_429`.
  - W `analyze_job` dodano przekazanie `is_429=True` przy przekroczeniu limitu 429 (Retry-After > 120s).
- `main.py`:
  - Dodano obsługę `is_429` w pętli analizy ofert.
  - W przypadku 429:
    - Logowanie zdarzenia do `usage_log`.
    - Oznaczenie oferty jako `Needs Review` (zapis do bazy z `classification="Needs Review"`).
    - Kontynuacja pętli (z `continue`).

## Testy
- Uruchomiono zestaw testów regresyjnych (41 testów zakończonych sukcesem).
- Dodano test `tests/test_groq_429_logic.py`, który weryfikuje logowanie do `usage_log` oraz wykrywanie flagi `is_429` w `fallback_analysis`.

## Pozostałe ryzyka
- `classification="Needs Review"` nie jest obsługiwane przez żaden automatyczny proces (wymaga ręcznego przeglądu).
- Zwiększona częstotliwość logowania 429 może wpłynąć na rozmiar `usage_log`.
