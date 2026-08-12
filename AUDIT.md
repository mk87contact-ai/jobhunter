# Audyt kodu — job-hunter-v1

## 1. Plan działania
1. Analiza — co robi system, jaka jest architektura i przepływ danych.
2. Diagnoza — przegląd każdego pliku pod kątem błędów, niespójności ze specyfikacją, ryzyk bezpieczeństwa i niezawodności.
3. Metody audytu — statyczna analiza (`py_compile`), przegląd logiki krok po kroku, testy jednostkowe ad hoc na kluczowych funkcjach, weryfikacja aktualności zależności zewnętrznych (model Gemini) przez wyszukiwanie.
4. Poprawki i finalna wersja.

## 2. Analiza
System pobiera oferty pracy (Adzuna/RemoteOK/Remotive, plik `fetchers.py` — nie dostarczony, poza zakresem audytu), ocenia je modelem Gemini względem profilu kandydata, waliduje odpowiedź JSON, zapisuje do SQLite z deduplikacją i generuje raport tekstowy.

## 3. Diagnoza — znalezione problemy

### Krytyczne
- **Wycofany model `gemini-1.5-flash`.** Potwierdzone wyszukiwaniem: seria Gemini 1.5/2.0 jest wygaszana (2.0 Flash — retirement 1 czerwca 2026), więc `google.generativeai.GenerativeModel("gemini-1.5-flash")` zwróci błąd 404 i cały system nie zadziała. To unieważnia deklarację „production ready" w oryginalnym opisie.
- **Deduplikacja po hashu nie działała.** `is_duplicate` liczył `hash_str`, ale nigdy go nie zapisywał ani nie porównywał — realnie sprawdzane było tylko dokładne dopasowanie `title+company+location`. Ta sama oferta pod innym URL-em (częste na agregatorach) przechodziła jako „nowa".
- **Brak throttlingu zapytań do Gemini.** Pętla w `main.py` odpytywała API bez żadnej przerwy — przy darmowym tierze (limit RPM) i >10 ofertach system nieuchronnie trafiał w błędy 429, częściowo maskowane przez ogólny `except Exception`.

### Ważne
- **Podatność na prompt injection.** Treść ogłoszenia (dane z zewnętrznego, niezaufanego źródła — może zawierać dowolny tekst) była wklejana bezpośrednio do promptu instruującego model, bez oddzielenia od instrukcji systemowych i bez polecenia ignorowania poleceń zawartych w treści. Osoba publikująca ogłoszenie mogła w teorii wpłynąć na wynik scoringu.
- **Niespójne wersjonowanie.** `config.py` definiował `ANALYSIS_VERSION`, ale `main.py` zapisywał na sztywno `"1.0"` — przy zmianie logiki oceny wersja w bazie nie odzwierciedlałaby rzeczywistości.
- **Kruchy dostęp pozycyjny do wierszy SQLite** (`row[8]`, `row[2]` itd. w `main.py` i `report.py`) — każda zmiana schematu tabeli po cichu psuje wyświetlanie danych bez błędu w czasie działania.
- **Brak walidacji zmiennych środowiskowych na starcie** — brak `GEMINI_API_KEY` ujawniał się dopiero w środku przetwarzania ofert, a nie przy starcie skryptu.
- **`insert_job` zakładał obecność wszystkich kluczy** przez indeksowanie słownika (`job["source"]` itd.) — brakujący klucz z fetcher'a powodował `KeyError` i przerywał cały przebieg zamiast pominąć jedną ofertę.

### Drobne
- Nowe połączenie SQLite otwierane w każdej funkcji bez wspólnego context managera — powielony kod, ryzyko niezamkniętych połączeń przy wyjątkach.
- `validator.py` nie wymuszał typów w zagnieżdżonych polach `key_factors` (np. `requirements` mogło być stringiem zamiast listy) — `report.py` mógłby się wywrócić przy iteracji.
- Deklaracja „✅ Testy" w podsumowaniu oryginału nie była poparta żadnymi testami — tylko instrukcją ręcznego uruchomienia.

## 4. Zastosowane metody audytu
- Analiza statyczna: `python3 -m py_compile` na wszystkich plikach.
- Przegląd bezpieczeństwa: analiza przepływu niezaufanych danych (opis oferty) do promptu LLM pod kątem prompt injection.
- Weryfikacja zależności zewnętrznej: sprawdzenie aktualnego statusu modeli Gemini przez wyszukiwanie (dokumentacja Google AI, sierpień 2026).
- Testy funkcjonalne ad hoc: walidator (`validate_analysis`) i deduplikacja (`is_duplicate` po URL i po hashu treści) zweryfikowane na przykładowych danych.

## 5. Zmiany w wersji poprawionej (v1.1)
- Model Gemini konfigurowalny przez `.env` (`GEMINI_MODEL`, domyślnie `gemini-2.5-flash-lite`) zamiast zaszytego na sztywno wycofanego `gemini-1.5-flash`.
- Realna deduplikacja po hashu treści (kolumna `content_hash` + indeks).
- Throttling zapytań do Gemini wg `GEMINI_RPM_LIMIT`.
- Odseparowanie treści ogłoszenia od instrukcji systemowych w promptcie + jawne polecenie ignorowania poleceń zawartych w treści ogłoszenia.
- Retry z backoffem dla błędów API (w tym rate limit).
- Spójne użycie `ANALYSIS_VERSION` z `config.py`.
- Dostęp do wierszy SQLite po nazwie kolumny (`sqlite3.Row`) zamiast indeksów.
- `validate_config()` sprawdzający wymagane zmienne środowiskowe na starcie.
- Bezpieczniejszy `insert_job` (walidacja wymaganych pól, `.get()` z sensownymi domyślnymi wartościami).
- `report.py` odporny na uszkodzony JSON w kolumnach `ats_keywords`/`key_factors`.

## Co pozostaje poza zakresem
`fetchers.py` nie zostało dostarczone w treści — nie zostało poddane audytowi. Zalecenie: przy kolejnym przeglądzie dodać ten plik, szczególnie pod kątem obsługi błędów HTTP i limitów API Adzuny/RemoteOK/Remotive.
