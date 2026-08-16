import bootstrap_paths  # noqa: F401 (dodaje ścieżki do przeniesionych modułów)
import db
import risk_scorer

def backfill_risk_factors():
    jobs = db.get_all_jobs()
    print(f"Backfilling {len(jobs)} jobs...")
    count = 0
    for job in jobs:
        job_id = job['id']
        risk_result = risk_scorer.score_risk(job)
        if db.upsert_risk_factors(job_id, risk_result):
            count += 1
    print(f"Successfully backfilled {count} jobs.")

if __name__ == "__main__":
    backfill_risk_factors()
