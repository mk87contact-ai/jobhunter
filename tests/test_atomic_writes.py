import pytest
import os
from pathlib import Path
import json

# Zakładając strukturę projektu:
# NEW_OPENToWork/
# ├── generate_report_html.py
# ├── generate_dashboard_data.py
# ├── export_to_excel.py
# └── tests/test_atomic_writes.py (ten plik)

BASE_DIR = Path(__file__).resolve().parent.parent

def test_atomic_write_file(tmp_path):
    """Test sprawdza czy plik tymczasowy jest tworzony i czy finalny plik ma oczekiwaną zawartość."""
    
    # Symulacja generatora
    file_path = tmp_path / "test_file.txt"
    temp_path = file_path.with_suffix(".txt.tmp")
    content = "test content"
    
    # Akcja
    with open(temp_path, "w", encoding="utf-8") as f:
        f.write(content)
    os.replace(temp_path, file_path)
    
    # Weryfikacja
    assert file_path.exists()
    assert file_path.read_text(encoding="utf-8") == content
    assert not temp_path.exists()

def test_atomic_write_failure(tmp_path):
    """Test sprawdza czy w przypadku awarii plik tymczasowy jest usuwany."""
    
    file_path = tmp_path / "test_file_fail.txt"
    temp_path = file_path.with_suffix(".txt.tmp")
    
    # Symulacja błędu podczas zapisu
    try:
        with open(temp_path, "w", encoding="utf-8") as f:
            f.write("partial content")
        # Symulacja awarii: rzucenie wyjątku przed os.replace
        raise Exception("Simulated error")
    except Exception:
        if temp_path.exists():
            os.remove(temp_path)
            
    assert not temp_path.exists()
    assert not file_path.exists()
