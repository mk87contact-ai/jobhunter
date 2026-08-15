# Plan Integracji: Brevo i Katalogi Aplikacyjne

Niniejszy dokument opisuje plan bezpiecznej integracji systemu powiadomień e-mail (Brevo) oraz wprowadzenia struktury katalogów aplikacyjnych w systemie JobHunter.

---

## 1. Integracja Brevo (Komunikacja e-mail)

### A. Konfiguracja
W pliku `.env.example` należy dodać nowe zmienne:
```env
BREVO_API_KEY=your_api_key_here
BREVO_FROM_EMAIL=your_email@example.com
BREVO_SENDER_NAME=JobHunter Bot
```

W pliku `config.py` dodać:
```python
BREVO_API_KEY = os.getenv("BREVO_API_KEY")
BREVO_FROM_EMAIL = os.getenv("BREVO_FROM_EMAIL")
BREVO_SENDER_NAME = os.getenv("BREVO_SENDER_NAME", "JobHunter")
```

### B. Moduł `notifications.py`
Utworzyć nowy moduł w głównym katalogu, który opakowuje komunikację z API Brevo:
- Zastosowanie biblioteki `requests` do wywołań REST API (Transactional Emails).
- Funkcja: `send_followup(to_email, subject, body)`.
- **Bezpieczeństwo**: Jeśli `BREVO_API_KEY` nie jest ustawiony, moduł powinien logować informację o braku konfiguracji i zwracać `False` zamiast rzucać wyjątek.

### C. Integracja z `task_engine.py`
- Weryfikacja: `task_engine` powinien sprawdzić `config.BREVO_API_KEY` przed próbą wysyłki.
- Przepływ: Po wykryciu przeterminowanego `next_action_date` dla aplikacji, wywołanie `notifications.send_followup`.
- **Testy**: W testach (`tests/`) należy całkowicie wykluczyć `notifications.py` poprzez mockowanie lub brak konfiguracji klucza API.

---

## 2. Katalogi Aplikacyjne (`applications/`)

### A. Struktura
Utworzenie głównego katalogu `/home/debian/NEW_OpenToWork/NEW_OPENToWork/applications/`.
Każda aplikacja otrzymuje osobny podfolder: `applications/{job_id}_{company_slug}/`.

### B. Zawartość folderu
- `cv.docx` / `cv.pdf`: Wersja CV użyta do tej konkretnej aplikacji.
- `cover_letter.pdf`: List motywacyjny.
- `metadata.json`: Status aplikacji, data wysyłki, link do oferty (dane dublujące bazę dla celów archiwalnych/niezależnych).

### C. Powiązanie z bazą (`db.py`)
- Folder nie wymaga zmian w schemacie DB, jeśli ID oferty jest unikalne.
- Operacje na plikach powinny być synchronizowane przez `task_engine.py` w momencie zmiany statusu na "Aplikowano".

---

## 3. Punkty Ryzyka

| Obszar | Ryzyko | Minimalizacja |
| :--- | :--- | :--- |
| **Brevo** | Wyciek klucza API | Używanie wyłącznie zmiennych środowiskowych, brak commitowania `.env`. |
| **Brevo** | Spam / Niechciane maile | Wysyłka tylko po jawnej konfiguracji (fail-closed). |
| **Katalogi** | Niespójność baza/folder | Automatyczne tworzenie folderów tylko przez moduł aplikacji (nie ręcznie). |
| **Katalogi** | Przepełnienie dysku | Limitowanie liczby przechowywanych wersji dokumentów. |

---

## 4. Podsumowanie działań
1. Aktualizacja `.env.example` i `config.py`.
2. Implementacja `notifications.py` (fail-closed).
3. Implementacja logicznego powiązania `task_engine.py` -> `notifications.py`.
4. Utworzenie struktury `applications/` i modułu zarządzania plikami.
