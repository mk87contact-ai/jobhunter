#!/usr/bin/env python3
import sqlite3
import hashlib
import json
import os
import shutil
import sys
import argparse
from datetime import datetime
import subprocess

# Ścieżka bazowa
REPO_ROOT = "/home/debian/NEW_OpenToWork/NEW_OPENToWork/"
SOURCE_DB = os.path.join(REPO_ROOT, "jobs.db")
BACKUP_BASE_DIR = os.path.join(REPO_ROOT, "backup")

def get_git_info():
    try:
        commit = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
        branch = subprocess.check_output(["git", "branch", "--show-current"], text=True).strip()
        status = subprocess.check_output(["git", "status", "--short"], text=True)
        return commit, branch, "CLEAN" if not status else "UNCOMMITTED CHANGES"
    except Exception:
        return "N/A", "N/A", "NOT_A_GIT_REPO"

def get_db_stats(db_path):
    conn = sqlite3.connect(db_path)
    c = conn.cursor()
    c.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = [row[0] for row in c.fetchall()]
    stats = {}
    for table in tables:
        c.execute(f"SELECT count(*) FROM {table};")
        stats[table] = c.fetchone()[0]
    conn.close()
    return stats

def run_integrity_check(db_path):
    conn = sqlite3.connect(db_path)
    c = conn.cursor()
    c.execute("PRAGMA integrity_check;")
    res = c.fetchone()[0]
    c.execute("PRAGMA foreign_key_check;")
    fk_res = c.fetchall()
    conn.close()
    return res == "ok", fk_res

def calculate_sha256(file_path):
    sha256 = hashlib.sha256()
    with open(file_path, "rb") as f:
        while chunk := f.read(8192):
            sha256.update(chunk)
    return sha256.hexdigest()

def backup_procedure(dry_run=False):
    print(f"--- STARTING {'DRY-RUN' if dry_run else 'BACKUP'} PROCEDURE ---")
    
    # Verify Source
    if not os.path.exists(SOURCE_DB):
        print(f"ERROR: Source DB not found at {SOURCE_DB}")
        return

    # 1. Setup
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    checkpoint_dir = os.path.join(BACKUP_BASE_DIR, timestamp)
    backup_db = os.path.join(checkpoint_dir, "jobs.db")
    recovery_test_db = os.path.join(checkpoint_dir, "recovery_test.db")
    
    if dry_run:
        print(f"PREVIEW:")
        print(f"  Source DB: {SOURCE_DB}")
        print(f"  Backup dir: {checkpoint_dir}")
        print(f"  Git status: {get_git_info()}")
        print(f"  Stats: {get_db_stats(SOURCE_DB)}")
        print(f"  Integrity check: {run_integrity_check(SOURCE_DB)}")
        return

    os.makedirs(checkpoint_dir, exist_ok=True)
    
    # 2. Source Checks
    integrity_ok, fk_violations = run_integrity_check(SOURCE_DB)
    if not integrity_ok: raise Exception("Source DB Integrity Check Failed")
    
    # 3. Perform Atomic Backup
    src_conn = sqlite3.connect(SOURCE_DB)
    dst_conn = sqlite3.connect(backup_db)
    with dst_conn:
        src_conn.backup(dst_conn)
    dst_conn.close()
    src_conn.close()
    
    # 4. Verify Backup
    b_integrity_ok, b_fk_violations = run_integrity_check(backup_db)
    if not b_integrity_ok: raise Exception("Backup DB Integrity Check Failed")
    
    # 5. Recovery Test
    shutil.copy2(backup_db, recovery_test_db)
    r_integrity_ok, r_fk_violations = run_integrity_check(recovery_test_db)
    
    # 6. Generate Manifest
    stats = get_db_stats(SOURCE_DB)
    b_stats = get_db_stats(backup_db)
    
    manifest = {
        "backup_id": timestamp,
        "source_integrity": integrity_ok,
        "backup_integrity": b_integrity_ok,
        "recovery_integrity": r_integrity_ok,
        "table_match": stats == b_stats,
        "git_info": get_git_info()
    }
    
    with open(os.path.join(checkpoint_dir, "manifest.json"), "w") as f:
        json.dump(manifest, f, indent=4)
        
    print(f"--- BACKUP COMPLETED: {checkpoint_dir} ---")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    backup_procedure(args.dry_run)
