# JobHunter

Automatyczny system analizy ofert pracy wykorzystujący AI (Groq) oraz API Adzuna.

## Instalacja

1. Utwórz wirtualne środowisko:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```
2. Zainstaluj zależności:
   ```bash
   pip install -r requirements.txt
   ```

## Konfiguracja

Stwórz plik `.env` na podstawie `.env.example` i uzupełnij wymagane zmienne:
- `ADZUNA_APP_ID`, `ADZUNA_APP_KEY`
- `GROQ_API_KEY`, `GROQ_MODEL`
- `MY_LOCATION`, `AI_PROVIDER=groq`

## Uruchomienie

- Analiza ofert: `python3 main.py`
- Generowanie raportu: `python3 report.py --days 1`

## Personalizacja CV

Skoroszyt `Personalizacja_CV.xlsx` zawiera:
- **Baza_Ofert**: Lista analizowanych ofert.
- **Słowa_Kluczowe_ATS**: Słowa kluczowe podzielone na kategorie.
- **Mapa_CV**: Mapowanie sekcji dla wybranych CV.
- **Personalizacja**: Arkusz do personalizacji treści dla konkretnej oferty.
- **KPI**: Podsumowanie statystyk aplikacji.
