"""
Dodaje podfoldery z modułami-bibliotekami do sys.path, żeby stare
importy w stylu "import db" / "from config import X" działały bez zmian
mimo że pliki fizycznie leżą teraz w podfolderach (core/, services/...).
"""
import os
import sys

_ROOT = os.path.dirname(os.path.abspath(__file__))
_SUBFOLDERS = (
    "core",
    "services/fetching",
    "services/scoring",
    "services/content",
    "services/applications",
    "services/notifications",
    "services/cv",
    "services/monitoring",
)
for _sub in _SUBFOLDERS:
    _p = os.path.join(_ROOT, _sub)
    if os.path.isdir(_p) and _p not in sys.path:
        sys.path.insert(0, _p)
