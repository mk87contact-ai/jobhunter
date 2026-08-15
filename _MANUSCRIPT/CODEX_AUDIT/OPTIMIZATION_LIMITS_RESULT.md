# Raport: Optymalizacja Limitów API (Darmowe Plany)

## Zmiany w config.py
Ustawiono domyślne limity dla bezpiecznego korzystania z darmowych planów API:
- `MAX_OFFERS_PER_RUN` = 10
- `GROQ_RPM_LIMIT` = 7
- `ADZUNA_MAX_PAGES` = 1
- `AI_CACHE_ENABLED` = true
- `ALERT_THRESHOLD_GROQ_DAILY` = 300
- `ALERT_THRESHOLD_ADZUNA_DAILY` = 30
- `ALERT_THRESHOLD_SERPAPI_MONTHLY` = 200

## Zmiany w .env.example
Dodano powyższe zmienne do pliku `.env.example` wraz z komentarzami uzasadniającymi wybór wartości.

## Testy
- `tests/test_offline.py` (9/9 PASS)

## Wnioski
Limity są konserwatywne i dostosowane do darmowych planów API, co pozwoli uniknąć przekroczenia limitów i zablokowania usług.
