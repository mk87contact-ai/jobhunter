# Kontrakt modułu: `cv_tailoring.py`

## 1. Dane wejściowe
Każda główna funkcja modułu przyjmuje:
- `job_id` (int): Identyfikator oferty pracy w bazie `jobs`.
- `profile_id` (int, domyślnie `1`): Identyfikator profilu kariery (z `master_career_profile`).
- `template_name` (str, opcjonalnie, domyślnie "GLOBAL"): Nazwa szablonu używanego do generowania CV.

## 2. Dane wyjściowe
Moduł zwraca (lub zapisuje) następujące artefakty:
- **Macierz dopasowania** (`list[dict]`): Struktura zawierająca porównanie wymagań oferty z umiejętnościami profilu (np. `{"skill": "Python", "match": bool, "reason": str}`).
- **CV w Markdown** (`str`): Pełna treść CV sformatowana w Markdown.
- **List motywacyjny** (`str`): Treść listu motywacyjnego w Markdown.
- **Raport luk** (`list[str]`): Lista brakujących umiejętności lub doświadczeń wymaganych przez ofertę.

## 3. Lokalizacja plików
Wszystkie pliki generowane są w katalogu aplikacji zdefiniowanym w `application_folders.py`:
- `applications/{job_id}_{application_id}/CV/tailored_cv.md`
- `applications/{job_id}_{application_id}/CoverLetters/cover_letter.md`
- `applications/{job_id}_{application_id}/metadata.json` (aktualizacja listy plików w sekcji `documents`).

## 4. Definicje funkcji

```python
def analyze_job_requirements(job_id: int) -> dict:
    """
    Ekstrakcja i analiza wymagań z opisu oferty (używa AI).
    Zwraca ustrukturyzowany słownik wymagań.
    """
    pass

def match_profile_to_job(profile_id: int, job_id: int) -> list[dict]:
    """
    Porównuje profil z wymaganiami oferty.
    Zwraca macierz dopasowania.
    """
    pass

def generate_tailored_cv(job_id: int, profile_id: int, template_name: str = "GLOBAL") -> str:
    """
    Generuje treść CV w Markdown dostosowaną do oferty.
    """
    pass

def generate_cover_letter(job_id: int, profile_id: int) -> str:
    """
    Generuje treść listu motywacyjnego w Markdown.
    """
    pass

def generate_gap_report(job_id: int, profile_id: int) -> list[str]:
    """
    Generuje raport luk (brakujących kompetencji).
    """
    pass

def save_tailored_documents(job_id: int, application_id: int) -> dict:
    """
    Wywołuje generatory, zapisuje pliki w odpowiednich folderach 
    i aktualizuje metadane aplikacji.
    Zwraca ścieżki do zapisanych plików.
    """
    pass
```
