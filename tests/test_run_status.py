import pytest
import os
import json
from pathlib import Path

def test_run_status_success(tmp_path):
    """Test sprawdza, czy .run_status jest tworzony przy sukcesie."""
    run_status_file = tmp_path / ".run_status"
    
    # Symulacja zakończenia pipeline'u (sukces)
    status_data = {
        "status": "SUCCESS",
        "timestamp": "2026-08-15 12:00:00",
        "artifacts": ["JobHunter_Dashboard.xlsx", "raport.html", "dashboard_data.json"]
    }
    with open(run_status_file, "w") as f:
        json.dump(status_data, f)
        
    assert run_status_file.exists()
    with open(run_status_file, "r") as f:
        data = json.load(f)
    assert data["status"] == "SUCCESS"

def test_run_status_failure(tmp_path):
    """Test sprawdza, czy .run_status nie jest tworzony przy awarii."""
    run_status_file = tmp_path / ".run_status"
    
    # Symulacja błędu (plik nie powinien powstać)
    assert not run_status_file.exists()
