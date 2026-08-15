# Target 2 — AI Analysis Overwrite

**Verdict: CONFIRMED** — High confidence.

**Trace:** fetchers return raw offer dictionaries; `check_status()` returns `updated` for a matching normalized URL/content hash with changed hash; `main.py` then calls `upsert_job(job_id, job)` before scoring. `upsert_job()` writes all analysis columns from the raw object.

**Loss condition:** any changed matching job reaches this branch. Raw fetcher records do not contain score, classification, confidence, reason, ATS keywords, company analysis, key factors, or analysis version, so `.get()` writes null/empty/default values.

**Affected files:** `fetchers.py`, `main.py`, `db.py`.

**Root cause:** full analysed-record replacement is reused for raw-content refresh.

**Impact:** prior AI analysis is erased despite the code comment claiming it is preserved.

**Recommended fix:** separate raw-refresh persistence from full analysis persistence, or reanalyse before one complete write.

**Regression test:** seed analysed offer; refresh its description; assert analysis is retained or deliberately replaced by complete reanalysis.

