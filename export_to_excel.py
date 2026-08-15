import sqlite3
import openpyxl
import json
import logging
from datetime import datetime

from pathlib import Path

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("export_to_excel")

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "jobs.db"
EXCEL_PATH = BASE_DIR / "JobHunter_Dashboard.xlsx"
SHEET_NAME = "Aplikacje i Oferty"

def export_jobs_to_excel():
    # 1. Connect to DB and fetch jobs
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute("SELECT id, date_added, title, company, location, url, ats_keywords, salary_min, salary_max, priority, next_action, next_action_date FROM jobs")
    jobs = c.fetchall()
    conn.close()

    # 2. Load Excel
    wb = openpyxl.load_workbook(EXCEL_PATH, data_only=False)
    if SHEET_NAME not in wb.sheetnames:
        logger.error(f"Arkusz {SHEET_NAME} nie istnieje!")
        return
    ws = wb[SHEET_NAME]

    # 3. Identify existing URLs (for deduplication)
    # Mapping Link column index (assuming Link is col 6, F)
    # Columns in Baza_Ofert: ID(A), Data(B), Tytuł(C), Firma(D), Lok(E), Link(F)...
    existing_urls = set()
    for row in ws.iter_rows(min_row=2, values_only=True):
        if row[5]: # Link column
            existing_urls.add(row[5])

    added_count = 0
    skipped_count = 0

    # 4. Append new jobs
    for job in jobs:
        url = job["url"]
        if url in existing_urls:
            skipped_count += 1
            continue
            
        ats_keywords = ", ".join(json.loads(job["ats_keywords"] or "[]"))
        
        # ID, Data dodania, Tytuł, Firma, Lokalizacja, Link, Status, Dopasowane CV, Kluczowe słowa ATS, Notatki, Salary Min, Salary Max, Priority, Next Action, Next Action Date
        ws.append([
            job["id"],
            job["date_added"],
            job["title"],
            job["company"],
            job["location"],
            job["url"],
            "Nowa",
            None,
            ats_keywords,
            None,
            job["salary_min"],
            job["salary_max"],
            job["priority"],
            job["next_action"],
            job["next_action_date"]
        ])
        added_count += 1
        existing_urls.add(url)

    # 5. Save
    wb.save(EXCEL_PATH)
    logger.info(f"Eksport zakończony: dopisano {added_count} ofert, pominięto {skipped_count} duplikatów.")

if __name__ == "__main__":
    export_jobs_to_excel()
