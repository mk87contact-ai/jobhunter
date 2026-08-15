# JobHunter CRM 2.0

JobHunter to zestaw narzędzi do automatyzacji poszukiwania pracy, analizy ofert oraz budowania marki osobistej.

## Główne funkcje
- Automatyczne pobieranie ofert z wielu źródeł (Adzuna, RemoteOK, Remotive).
- Analiza dopasowania ofert przy użyciu AI.
- Śledzenie aplikacji i zadań.
- Generowanie spersonalizowanych CV i listów motywacyjnych.

## Instalacja i uruchomienie
1. Sklonuj repozytorium.
2. Utwórz środowisko wirtualne: `python3 -m venv venv`
3. Aktywuj środowisko: `source venv/bin/activate`
4. Zainstaluj zależności: `pip install -r requirements.txt`
5. Skopiuj `.env.example` do `.env` i uzupełnij wymagane klucze API.
6. Uruchom dzienny cykl: `./run_daily.sh`

## Uwaga dot. bezpieczeństwa
**NIGDY** nie commituj pliku `.env` ani plików z bazami danych zawierającymi realne dane.

## Licencja
Projekt objęty licencją MIT.
