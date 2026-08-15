# Rozdział IV: Automatyzacja i Raportowanie

## Wprowadzenie Merytoryczne
Rozdział IV skupia się na warstwie automatyzacji procesów (cron, skrypty powłoki) oraz raportowania wyników (dashboardy, raporty HTML). Te komponenty stanowią "twarz" systemu JobHunter, umożliwiając użytkownikowi bieżące monitorowanie stanu procesów aplikacyjnych.

## Pełny Wykład Merytoryczny

### 1. Pipeline Produkcyjny (`run_daily.sh`)
Główny skrypt sterujący procesem przetwarzania. Implementuje mechanizm blokady (`flock`) i zarządza sekwencyjnym uruchamianiem modułów.

Pełny kod: patrz załącznik [run_daily.sh.md](zalaczniki_kod/run_daily.sh.md)

### 2. Raportowanie HTML (`generate_report_html.py`)
Generuje wizualny raport w formacie HTML z lejkiem dopasowania i KPI.

Pełny kod: patrz załącznik [generate_report_html.py.md](zalaczniki_kod/generate_report_html.py.md)

### 3. Dashboard Interaktywny (`generate_dashboard_data.py`)
Przygotowuje dane w formacie JSON dla dashboardu CRM.

Pełny kod: patrz załącznik [generate_dashboard_data.py.md](zalaczniki_kod/generate_dashboard_data.py.md)

## Studium Przypadku: Codzienna synchronizacja
Proces automatyzacji zaczyna się o godzinie 8:00 (cron). `run_daily.sh` blokuje możliwość uruchomienia drugiego procesu, wykonuje `main.py`, a po sukcesie generuje raporty (HTML, JSON), kończąc synchronizacją zmian w systemie kontroli wersji Git.

## Kluczowe Wnioski (Takeaways)
*   Automatyzacja opiera się na prostym modelu sekwencyjnym, co jest wystarczające dla fazy MVP.
*   Zależności między skryptami wymagają poprawnej obsługi błędów (exit codes).
*   Dashboardy są generowane "na zimno" (statycznie), co upraszcza infrastrukturę, ale ogranicza interaktywność w czasie rzeczywistym.

## Miejsce na Komentarze i Refleksje Czytelnika
> __________________________________________________________________________
> __________________________________________________________________________
