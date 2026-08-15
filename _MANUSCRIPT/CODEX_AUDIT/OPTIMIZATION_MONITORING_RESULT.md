# Optymalizacja Monitoringu API

## Zmienione pliki
- `db.py`: Dodano tabelę `usage_log` oraz funkcję `log_usage`.
- `monitor.py`: Nowy moduł sprawdzający zużycie API.
- `main.py`: Dodano logowanie zużycia analizy AI (Groq).
- `fetchers.py`: Dodano logowanie zapytań do Adzuna i SerpApi.
- `run_daily.sh`: Dodano wywołanie monitora po zakończeniu potoku.
- `tests/test_monitor.py`: Nowe testy jednostkowe.

## Testy
- `tests/test_monitor.py` (3/3 PASS)

## Ryzyka
- `usage_log` może szybko rosnąć przy dużej liczbie zapytań; wymaga okresowego czyszczenia (czego zadanie nie obejmowało).
- Monitorowanie jest reaktywne (sprawdzane raz dziennie); nie zatrzymuje zapytań w trakcie działania procesu (tylko alarmuje).
