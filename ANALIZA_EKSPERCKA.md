# ANALIZA EKSPERCKA – System JOBHUNTER

**Data:** 2026-08-14
**Git:** 34e2c1a (przykładowy hash ostatniego commita)

## 1. Mapa systemu i przepływ danych
System opiera się na cyklicznej automatyzacji uruchamianej przez `cron`.
Przepływ:
1. `run_daily.sh` (blokada `flock`)
2. `main.py` -> `fetchers.py` (Pobieranie: Adzuna/RemoteOK/Remotive)
3. `main.py` -> `scorer.py` (AI Analysis via Groq/Gemini, Validation via `validator.py`)
4. `db.py` (Zapis/Aktualizacja ofert w SQLite `jobs.db`)
5. `export_to_excel.py` (Eksport do `JobHunter_Dashboard.xlsx`)
6. `generate_report_html.py` (Generowanie raportu `raport.html`)
7. `generate_dashboard_data.py` (Generowanie JSON dla interaktywnego dashboardu)
8. `git commit` (Zatwierdzanie zmian w repozytorium)

## 2. Struktury danych

### 2.1 Baza danych SQLite (`jobs.db`)
- Tabela `jobs`: 96 rekordów. Schemat zawiera: id, source, title, company, location, description, url, normalized_url, date_added, content_hash, score, classification, confidence, score_reason, ats_keywords, company_report, company_confidence, key_factors, applied, analysis_version, created_at, salary_min, salary_max, priority, next_action, next_action_date.
- Tabela `risk_factors`: 0 rekordów. (Wymaga aktywacji logiki scoringu ryzyka).

### 2.2 Arkusze Excel
- `JobHunter_Dashboard.xlsx`: 4 arkusze (Aplikacje i Oferty, Dashboard KPI, Statystyki Systemu, Konfiguracja).
- `Personalizacja_CV.xlsx`: 5 arkuszy (Baza_Ofert, Słowa_Kluczowe_ATS, Mapa_CV, Personalizacja, KPI).

### 2.3 Struktura JSON Dashboardu (`dashboard_data.json`)
Struktura: `meta`, `funnel` (Aplikacje, Odpowiedzi, Rozmowy, Oferty - wymagają mapowania z statusów), `kpis` (Match Rate, Risk, Efficiency), `monthly`, `recruitmentPipeline`, `financial`, `insights`.

## 3. Rekomendacje eksperckie

### 3.1 Normy czasowe
- **Automatyzacja:** Cron co 12h jest wystarczający.
- **Follow-up:** Wprowadzenie pola `next_action_date` i automatyczne flagowanie ofert, gdzie `next_action_date` jest mniejsze od `today`. Optymalny czas follow-up: 7-10 dni od aplikacji.
- **Aktualizacja ryzyka:** Ryzyko powinno być sprawdzane przy każdej aktualizacji oferty w `main.py`.

### 3.2 Filtrowanie i sortowanie
- Konieczne dodanie szybkich filtrów w Dashboardzie HTML: `Priority`, `Classification`, `Next Action`, `Salary Range`.
- Sortowanie ofert po `score` i `created_at`.

### 3.3 Listy rozwijane (Dropdowns)
Należy ujednolicić listy w `config.py` i `db.py` oraz UI:
- `STATUS`: (zgodnie z briefem: DISCOVERED, SHORTLISTED, CV_PREPARATION, APPLICATION_SENT, WAITING, FOLLOW_UP, SCREENING, INTERVIEW, OFFER, REJECTED, ARCHIVED).
- `PRIORITY`: (CRITICAL, HIGH, MEDIUM, LOW).

### 3.4 Interaktywność
- Klikalne segmenty lejka w `raport.html` (przejście do filtered view).
- Sortowanie tabeli ofert w `raport.html`.
- Tooltipy z detalami ryzyka w `raport.html`.

### 3.5 Korelacje danych
- `Baza_Ofert` (Excel) powinna automatycznie synchronizować się z `jobs.db` po `normalized_url`.
- `Personalizacja` (Excel) powinna używać VLOOKUP z `Baza_Ofert` aby pobierać słowa kluczowe ATS dla danej oferty.

## 4. Priorytetyzacja wdrożenia

| Priorytet | Zadanie |
| :--- | :--- |
| **KRYTYCZNE** | Naprawa logiki wypełniania `risk_factors` w `scorer.py` / `main.py`. |
| **WAŻNE** | Mapowanie statusów SQL na etapy lejka w `generate_dashboard_data.py`. |
| **WAŻNE** | Dodanie pól `Priority`, `Salary`, `Next Action` do widoku Excela. |
| **OPCJONALNE** | Interaktywny dashboard HTML (zaawansowane wykresy JS). |
| **OPCJONALNE** | Implementacja FAZY F (Content Library, CV Factory). |
EOF
