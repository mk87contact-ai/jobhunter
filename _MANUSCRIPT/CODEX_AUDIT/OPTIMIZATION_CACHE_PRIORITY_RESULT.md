# Optymalizacja: Cache AI i Priorytetyzacja

## Zadanie 1: Cache AI
- Utworzono tabelę `ai_cache` w `jobs.db`.
- Zaimplementowano `_compute_cache_key` w `db.py` (deterministyczny klucz).
- W `main.py` dodano logikę: przed analizą AI sprawdzany jest cache. Jeśli wpis istnieje i jest świeży (< 7 dni), wyniki są pobierane z cache.

## Zadanie 2: Priorytetyzacja
- W `main.py` dodano sortowanie ofert przed analizą według priorytetu (`CRITICAL` > `HIGH` > `MEDIUM` > `LOW`), następnie wyniku (`score`) i daty dodania (`created_at`).

## Testy
- `tests/test_ai_cache.py` (PASSED)
- `tests/test_priority_sort.py` (PASSED)

## Ryzyka
- Cache AI opiera się na hashu opisu (hashlib.md5), co przy bardzo dużych różnicach w opisach może prowadzić do dużej liczby wpisów.
- Priorytetyzacja zależy od pól `priority` i `score`, które muszą być poprawnie wypełnione w bazie danych.
