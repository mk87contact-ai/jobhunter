import bootstrap_paths  # noqa: F401 (dodaje ścieżki do przeniesionych modułów)
import sys
import time
import os
import signal
import logging
import random
from logging.handlers import RotatingFileHandler
from datetime import datetime
from config import (
    GEMINI_RPM_LIMIT, FREE_TIER_ONLY, GEMINI_MODEL, GEMINI_API_KEY, AI_PROVIDER, GROQ_API_KEY, MAX_OFFERS_PER_RUN
)
from db import init_db, insert_job, check_status, get_new_jobs, upsert_risk_factors, get_job
import risk_scorer
from fetchers import fetch_all
from scorer import analyze_job
from validator import validate_analysis

LOG_FILE = "system.log"
CONSECUTIVE_DB_ERRORS_MAX = 5

# Konfiguracja logowania z rotacją
logger = logging.getLogger("jobhunter")
logger.setLevel(logging.INFO)

# Handler plikowy z rotacją (5 MB, 3 kopie)
file_handler = RotatingFileHandler(
    LOG_FILE, maxBytes=5*1024*1024, backupCount=3, encoding="utf-8"
)
file_handler.setFormatter(logging.Formatter(
    '%(asctime)s %(levelname)s [%(name)s] %(message)s'
))

# Handler konsolowy
console_handler = logging.StreamHandler()
console_handler.setFormatter(logging.Formatter(
    '%(asctime)s %(levelname)s %(message)s'
))

logger.addHandler(file_handler)
logger.addHandler(console_handler)

# Podłączamy logger do pozostałych modułów
logging.getLogger("jobhunter.fetchers").setLevel(logging.INFO)
logging.getLogger("jobhunter.scorer").setLevel(logging.INFO)
logging.getLogger("jobhunter.db").setLevel(logging.INFO)
logging.getLogger("jobhunter.validator").setLevel(logging.INFO)


class TokenBucket:
    """Prosty token bucket do kontroli RPM."""

    def __init__(self, rate_per_minute):
        self.rate = rate_per_minute / 60.0  # tokeny na sekundę
        self.tokens = float(rate_per_minute)
        self.max_tokens = float(rate_per_minute)
        self.last_refill = time.monotonic()

    def consume(self, tokens=1):
        """Konsumuje tokeny, czeka jeśli brak."""
        now = time.monotonic()
        elapsed = now - self.last_refill
        self.tokens = min(self.max_tokens, self.tokens + elapsed * self.rate)
        self.last_refill = now

        if self.tokens >= tokens:
            self.tokens -= tokens
            return True
        else:
            wait_time = (tokens - self.tokens) / self.rate
            logger.debug(f"Throttling: oczekiwanie {wait_time:.1f}s")
            time.sleep(wait_time)
            self.tokens = 0
            self.last_refill = time.monotonic()
            return True


def send_notification(title, content):
    try:
        if os.name == "posix":
            import subprocess
            subprocess.run(
                ["termux-notification", "--title", title,
                 "--content", content, "--priority", "high"],
                check=False
            )
    except Exception:
        pass


def acquire_lock():
    import fcntl
    lockfile = open("/tmp/jobhunter.lock", "w")
    fcntl.flock(lockfile, fcntl.LOCK_EX | fcntl.LOCK_NB)
    return lockfile


def sigint_handler(sig, frame):
    logger.info("Przerwane przez użytkownika (SIGINT).")
    sys.exit(0)


signal.signal(signal.SIGINT, sigint_handler)


def main():
    # --- Walidacja środowiska ---
    if AI_PROVIDER == "groq":
        if not GROQ_API_KEY:
            logger.error("❌ Brak GROQ_API_KEY. Ustaw w .env.")
            sys.exit(1)
    elif AI_PROVIDER == "gemini":
        if not GEMINI_API_KEY:
            logger.error("❌ Brak GEMINI_API_KEY. Ustaw w .env.")
            sys.exit(1)

        if FREE_TIER_ONLY and "gemini-1.5-flash" not in GEMINI_MODEL:
            logger.error(
                "❌ FREE_TIER_ONLY=true, ale GEMINI_MODEL nie zawiera "
                "'gemini-1.5-flash'. Zmień model lub wyłącz FREE_TIER_ONLY."
            )
            sys.exit(1)
    else:
        logger.error(f"❌ Nieznany AI_PROVIDER: {AI_PROVIDER}")
        sys.exit(1)

    # --- Lock file ---
    try:
        lock_fd = acquire_lock()
    except IOError:
        logger.warning("Inny proces jobhunter już działa – wychodzę.")
        sys.exit(0)

    logger.info("=== JobHunter v1.6 (Production) start ===")
    init_db()

    # --- Pobieranie ofert ---
    try:
        all_jobs = fetch_all()
    except Exception as e:
        logger.error(f"Błąd pobierania ofert: {e}")
        send_notification("❌ Błąd pobierania ofert", str(e)[:100])
        sys.exit(1)

    if not all_jobs:
        logger.info("Brak ofert do przetworzenia.")
        send_notification("ℹ️ Brak nowych ofert", "Spróbuj później.")
        sys.exit(0)

    logger.info(f"Pobrano {len(all_jobs)} ofert, start analizy...")

    # Losowa kolejność + limit przetwarzania
    random.shuffle(all_jobs)
    jobs_to_process = all_jobs[:MAX_OFFERS_PER_RUN]
    logger.info(
        f"Przetwarzam {len(jobs_to_process)} z {len(all_jobs)} ofert "
        f"(limit={MAX_OFFERS_PER_RUN}, kolejność losowa)"
    )

    # --- Sortowanie ofert ---
    # Priorytet: CRITICAL(4) > HIGH(3) > MEDIUM(2) > LOW(1)
    # Priority map:
    prio_map = {'CRITICAL': 4, 'HIGH': 3, 'MEDIUM': 2, 'LOW': 1}
    # Sortowanie: 1. Priority desc, 2. Score desc, 3. Created_at desc
    jobs_to_process.sort(
        key=lambda j: (prio_map.get(j.get('priority', 'MEDIUM'), 2), 
                       j.get('score', 0) or 0, 
                       j.get('created_at', '')),
        reverse=True
    )
    logger.info(f"Przetwarzam {len(jobs_to_process)} z {len(all_jobs)} ofert (posortowano wg priorytetu)")

    # --- Token bucket throttling ---
    bucket = TokenBucket(GEMINI_RPM_LIMIT)

    strong = good = weak = poor = errors = 0
    duplicates_skipped = 0
    updated_without_ai = 0
    new_analyzed = 0
    cache_hits = 0
    consecutive_db_errors = 0

    from db import get_ai_cache, set_ai_cache, _compute_cache_key

    for job in jobs_to_process:
        # Throttling przed każdą analizą
        bucket.consume(1)

        status, job_id = check_status(
            job["url"], job["title"], job["company"],
            job["location"], job["description"]
        )
        
        if status == "duplicate":
            duplicates_skipped += 1
            logger.info(f"[Dedup] oferta {job['title']} ma status duplicate – pominięto (duplikat)")
            continue

        if status == "updated":
            updated_without_ai += 1
            logger.info(f"[Dedup] oferta {job['title']} ma status updated – zaktualizowano bez AI")
            from db import upsert_job
            if upsert_job(job_id, job):
                record = get_job(job_id)
                risk_result = risk_scorer.score_risk(record)
                upsert_risk_factors(job_id, risk_result)
            continue
            
        new_analyzed += 1
        
        # --- Cache AI ---
        cache_key = _compute_cache_key(job["title"], job["company"], job["location"], job["description"])
        cached_analysis = get_ai_cache(cache_key)
        
        use_cache = False
        if cached_analysis:
            # Sprawdź świeżość (7 dni)
            created_at = datetime.fromisoformat(cached_analysis['created_at'])
            if (datetime.now() - created_at).days < 7:
                use_cache = True
                analysis = cached_analysis
                cache_hits += 1
                logger.info(f"[Cache] Hit dla: {job['title']}")
        
        if not use_cache:
            logger.info(f"[Dedup] oferta {job['title']} ma status new – analizowano AI")
            analysis = analyze_job(job["title"], job["company"], job["description"])
            if analysis:
                set_ai_cache(cache_key, analysis)
        
        if analysis is None:
            errors += 1
            logger.warning(f"Brak analizy dla: {job['title']}")
            continue

        valid, final = validate_analysis(analysis)
        if not valid:
            logger.warning(f"Nieprawidłowa analiza dla: {job['title']} – użyto fallbacku")
        else:
            logger.info(
                f"✅ {job['title'][:50]}... → {final['classification']} "
                f"({final['score']}/100, pewność {final['confidence']}%)"
            )

        record = {
            **job,
            "score": final["score"],
            "classification": final["classification"],
            "confidence": final["confidence"],
            "score_reason": final.get("score_reason", ""),
            "ats_keywords": final.get("ats_keywords", []),
            "company_report": final["company_analysis"].get("report", ""),
            "company_confidence": final["company_analysis"].get("confidence", "UNKNOWN"),
            "key_factors": final.get("key_factors", {}),
            "analysis_version": "1.7-groq"
        }
        
        success, job_id = insert_job(record)
        if success:
            record_with_id = get_job(job_id)
            risk_result = risk_scorer.score_risk(record_with_id)
            upsert_risk_factors(job_id, risk_result)
            
            # --- PATCH: Integrate Application and Tasks ---
            from db import insert_application, insert_task
            from task_engine import generate_next_actions
            status_map = {'Strong Fit': 'SHORTLISTED', 'Good Fit': 'READY', 'Weak Fit': 'DISCOVERED', 'Poor Fit': 'REJECTED'}
            status = status_map.get(final['classification'], 'DISCOVERED')
            app_id = insert_application(job_id, 1, status)
            if app_id != -1 and status != 'REJECTED':
                actions = generate_next_actions(job_id, app_id, status)
                for action in actions:
                    insert_task(job_id, app_id, action['description'], action['due_date'])
            # --- END PATCH ---

            if final["classification"] == "Strong Fit": strong += 1
            elif final["classification"] == "Good Fit": good += 1
            elif final["classification"] == "Weak Fit": weak += 1
            else: poor += 1
        else:
            consecutive_db_errors += 1
            if consecutive_db_errors >= CONSECUTIVE_DB_ERRORS_MAX:
                logger.critical("Zbyt wiele błędów bazy danych, kończę.")
                sys.exit(1)

    logger.info(f"Podsumowanie: {duplicates_skipped} pominiętych, {updated_without_ai} zaktualizowanych, {new_analyzed} przeanalizowanych.")

    # --- Podsumowanie ---
    summary = f"S:{strong} G:{good} W:{weak} P:{poor} Bł:{errors}"
    logger.info(f"=== Zakończono: {summary} ===")

    if strong > 0:
        send_notification(
            f"🔥 {strong} Strong Fit!",
            f"{good} dobrych, {weak} słabych."
        )
    elif good > 0:
        send_notification(
            f"👍 {good} Good Fit",
            "Warto przejrzeć raport."
        )
    else:
        send_notification("ℹ️ Brak mocnych dopasowań", summary)

    # --- TOP 3 ---
    print("\n--- TOP 3 ---")
    for j in get_new_jobs(3):
        print(
            f"{j['classification']} | {j['title']} @ {j['company']} "
            f"– {j['score']}/100"
        )


if __name__ == "__main__":
    main()
