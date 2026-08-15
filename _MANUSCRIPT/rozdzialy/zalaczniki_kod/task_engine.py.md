# Załącznik: task_engine.py
Ścieżka: /home/debian/NEW_OpenToWork/NEW_OPENToWork/task_engine.py

## Opis
Moduł systemu JobHunter.

## Kod źródłowy
```python
from datetime import datetime, timedelta

def generate_next_actions(job_id: int, application_id: int, status: str) -> list[dict]:
    today = datetime.now()
    follow_up_date = (today + timedelta(days=7)).strftime("%Y-%m-%d")
    today_str = today.strftime("%Y-%m-%d")
    
    actions = []
    if status == 'DISCOVERED':
        actions = [
            {"description": "Przygotuj CV dopasowane do oferty", "due_date": today_str},
            {"description": "Sprawdź firmę", "due_date": today_str}
        ]
    elif status == 'SHORTLISTED':
        actions = [
            {"description": "Wyślij aplikację w ciągu 48h", "due_date": today_str},
            {"description": "Zanotuj follow-up za 7 dni", "due_date": follow_up_date}
        ]
    elif status == 'READY':
        actions = [
            {"description": "Przygotuj list motywacyjny", "due_date": today_str}
        ]
    elif status == 'REJECTED':
        actions = []
        
    return actions

```
