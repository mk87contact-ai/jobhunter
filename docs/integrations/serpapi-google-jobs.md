# Integracja SerpApi Google Jobs

## Opis
Moduł integrujący JobHunter z SerpApi w celu pobierania ofert pracy z Google Jobs.

## Konfiguracja (`config.py` / `.env`)
- `SERPAPI_ENABLED`: Włącz/wyłącz integrację (true/false).
- `SERPAPI_API_KEY`: Twój klucz API SerpApi.
- `SERPAPI_SEARCH_QUERY`: Zapytanie (domyślnie oparte na `BROAD_KEYWORDS`).
- `SERPAPI_LOCATION`: Lokalizacja wyszukiwania.
- `SERPAPI_LANGUAGE`: Język (hl).
- `SERPAPI_COUNTRY`: Kraj (gl).

## Wymagania
Dodano zależność `serpapi` do `requirements.txt`.
EOF
,file_path: