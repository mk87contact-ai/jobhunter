# Audit: Dashboard Limitów API w Raporcie HTML

## Zmienione pliki
- `generate_report_html.py`: Dodano sekcję monitorowania limitów API pobierającą dane z `monitor.py` i progi z `config.py`.

## Testy
- `tests/test_offline.py` (9/9 PASS)

## Wyniki
- Sekcja "Limity API" została poprawnie dodana do wygenerowanego raportu `raport.html`.
- Statusy (OK/WARNING/CRITICAL) są kolorowane zgodnie z progami w `config.py`.

## Ryzyka
- Brak wpływu na logikę działania potoku – zmiany czysto prezentacyjne.
- Wymaga ponownego uruchomienia `generate_report_html.py` w celu odświeżenia statusów.
