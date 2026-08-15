import pytest
import os
import json
import shutil
from pathlib import Path
import application_folders

# Ustawienie tymczasowego katalogu na potrzeby testów
TEST_APPS_DIR = Path(__file__).resolve().parent.parent / "tests" / "tmp_apps"

@pytest.fixture(autouse=True)
def setup_teardown():
    if not TEST_APPS_DIR.exists():
        TEST_APPS_DIR.mkdir()
    # Nadpisujemy APPS_DIR w module testowanym
    application_folders.APPS_DIR = TEST_APPS_DIR
    yield
    # Sprzątanie
    shutil.rmtree(TEST_APPS_DIR)

def test_ensure_application_folder():
    job_id = 1
    app_id = 100
    folder = application_folders.ensure_application_folder(job_id, app_id)
    
    assert Path(folder).exists()
    assert (Path(folder) / "metadata.json").exists()
    assert (Path(folder) / "CV").exists()

def test_idempotency():
    job_id = 1
    app_id = 100
    application_folders.ensure_application_folder(job_id, app_id)
    # Drugie wywołanie
    folder = application_folders.ensure_application_folder(job_id, app_id)
    
    # Powinno zwrócić to samo
    assert Path(folder).exists()
    # Sprawdź czy metadata istnieje
    with open(Path(folder) / "metadata.json", "r") as f:
        meta = json.load(f)
    assert meta["application_id"] == app_id

def test_save_document():
    job_id = 1
    app_id = 100
    application_folders.ensure_application_folder(job_id, app_id)
    
    doc_path = application_folders.save_document(app_id, "CV", "test.pdf", b"content")
    
    assert Path(doc_path).exists()
    
    # Sprawdź metadane
    folder = next(TEST_APPS_DIR.glob(f"*_{app_id}"))
    with open(folder / "metadata.json", "r") as f:
        meta = json.load(f)
        
    assert "test.pdf" in meta["documents"]["cv"]

def test_list_documents():
    job_id = 1
    app_id = 100
    application_folders.ensure_application_folder(job_id, app_id)
    application_folders.save_document(app_id, "CV", "test.pdf", b"content")
    
    docs = application_folders.list_application_documents(app_id)
    assert "test.pdf" in docs["cv"]
