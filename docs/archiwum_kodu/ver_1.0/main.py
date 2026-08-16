import subprocess
import time
from datetime import datetime

from config import validate_config, ANALYSIS_VERSION, GEMINI_RPM_LIMIT
from db import init_db, check_status, insert_job, upsert_job, get_new_jobs
from fetchers import fetch_all
from scorer import analyze_job, verify_model
from validator import validate_analysis

LOG_FILE = "system.log"


def log(msg):
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(f"{datetime.now()}: {msg}\n")
    print(msg)


def send_notification(title, content):
    try:
        subprocess.run(
            ["termux-notification", "--title", title, "--content", content, "--priority", "high"],
            timeout=10,
        )
    except FileNotFoundError:
        pass  # nie-Termux env — brak powiadomień, nie traktujemy jako błąd
    except Exception as e:
        log(f"[Notify] Nie udało się wysłać powiadomienia: {e}")


def main():
    log("=== Rozpoczęcie polowania v1.2 ===")
    validate_config()
    init_db()

    ok, err = verify_model()
    if not ok:
        log(f"[Start] Model Gemini niedostępny lub nazwa nieprawidłowa: {err}")
        log("[Start] Sprawdź GEMINI_MODEL w .env. Przerywam przebieg.")
        return

    try:
        jobs = fetch_all()
    except Exception as e:
        log(f"[Fetch] Krytyczny błąd pobierania ofert: {e}")
        return

    log(f"Pobrano {len(jobs)} ofert.")

    strong = good = weak = poor = 0
    errors = 0
    skipped = 0

    # Throttling: przerwa między wywołaniami Gemini, żeby nie przekroczyć
    # limitu RPM darmowego tieru (poprzednia wersja waliła zapytania bez
    # żadnej przerwy — realny problem produkcyjny przy >10 ofertach).
    min_interval = 60.0 / max(GEMINI_RPM_LIMIT, 1)

    for raw in jobs:
        required_fields = ["url", "title", "company", "location", "description"]
        if any(f not in raw for f in required_fields):
            skipped += 1
            log(f"Pominięto rekord z brakującymi polami: {raw.get('title', '???')}")
            continue

        status, _ = check_status(raw["url"], raw["title"], raw["company"], raw["location"], raw["description"])
        if status == "duplicate":
            log(f"Duplikat: {raw['title']} @ {raw['company']}")
            continue
        is_update = (status == "updated")
        if is_update:
            log(f"Zmieniona treść (upsert): {raw['title']} @ {raw['company']}")

        start = time.monotonic()
        analysis = analyze_job(raw["title"], raw["company"], raw["description"])

        if analysis is None:
            errors += 1
            log(f"Błąd API dla: {raw['title']}")
            continue

        valid, final = validate_analysis(analysis)
        if not valid:
            log(f"Nieprawidłowy JSON dla: {raw['title']} – fallback")
        else:
            log(f"OK: {raw['title']} -> {final['classification']} ({final['score']})")

        job_record = {
            **raw,
            "score": final["score"],
            "classification": final["classification"],
            "confidence": final["confidence"],
            "score_reason": final.get("score_reason", ""),
            "ats_keywords": final.get("ats_keywords", []),
            "company_report": final["company_analysis"].get("report", ""),
            "company_confidence": final["company_analysis"].get("confidence", "UNKNOWN"),
            "key_factors": final.get("key_factors", {}),
            "analysis_version": ANALYSIS_VERSION,
        }

        saved = upsert_job(job_record) if is_update else insert_job(job_record)
        if saved:
            cls = final["classification"]
            if cls == "Strong Fit":
                strong += 1
            elif cls == "Good Fit":
                good += 1
            elif cls == "Weak Fit":
                weak += 1
            else:
                poor += 1

        # throttling do limitu RPM
        elapsed = time.monotonic() - start
        if elapsed < min_interval:
            time.sleep(min_interval - elapsed)

    summary = f"S:{strong} G:{good} W:{weak} P:{poor} Pominiętych:{skipped} Błędów:{errors}"
    log(summary)

    if strong > 0:
        send_notification(f"🔥 {strong} Strong Fit!", f"{good} dobrych. Sprawdź raport.")
    elif good > 0:
        send_notification(f"👍 {good} Good Fit", "Warto przejrzeć.")
    else:
        send_notification("ℹ️ Brak mocnych dopasowań", summary)

    print("\n--- TOP 3 ---")
    for row in get_new_jobs(3):
        print(f"{row['score']} | {row['title']} @ {row['company']} – {row['date_added']}")


if __name__ == "__main__":
    main()
