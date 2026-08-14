markdown

# JobHunter Career OS – English prompts for Gemini CLI (gemini-3.1-flash-lite)

Use one prompt at a time. After each step, review the diff and run `git commit` yourself.
The agent never commits, pushes, runs `main.py`/`run_daily.sh`, touches `.env`, or modifies files outside the scope.

Global rule to add to every prompt:
> If you encounter an ambiguity or the task would require changes outside the indicated scope, STOP and report the issue instead of guessing or modifying neighbouring files.

---

## ETAP 0 — Backup and sanity check

```text
[CONTEXT]
Project directory: /home/debian/NEW_OpenToWork/NEW_OPENToWork
Python + SQLite + Excel + HTML project.

[FILES TO READ]
- db.py (check DB path and functions)
- tests/test_offline.py (existing test style)

[TASK]
1. Run `git status --short` and report the result.
2. Create a database backup:
   `cp jobs.db jobs_backup_before_phase1.db`
   Then verify: `ls -la jobs_backup_before_phase1.db`
3. Count rows in key tables:
   `sqlite3 jobs.db "SELECT COUNT(*) FROM jobs; SELECT COUNT(*) FROM risk_factors;"`
4. Run offline tests without creating bytecode:
   `PYTHONDONTWRITEBYTECODE=1 /home/debian/NEW_OpenToWork/NEW_OPENToWork/venv/bin/python3 -m pytest tests/test_offline.py -v`

[DO NOT]
- Do not modify .env, main.py, run_daily.sh, or any file except the backup.
- Do not run main.py or run_daily.sh.
- Do not run git commit or git push.

[STOP CONDITION]
If the backup copy fails for any reason, stop and do not continue.

[ACCEPTANCE CRITERIA]
Backup exists with non-zero size; offline tests are green; report includes row counts and git status.

ETAP 1 — Master Career Profile (from config.py only, no invented data)
text

[CONTEXT]
Project directory: /home/debian/NEW_OpenToWork/NEW_OPENToWork
Table `master_career_profile` exists with 0 rows.
`config.py` contains `CANDIDATE_PROFILE` (skills, experience, industries, etc.) and `CAREER_PATHS`.
Directory `dokumenty_cv` contains the user's CV documents (PDF/DOCX).

[FILES TO READ]
- config.py — read CANDIDATE_PROFILE and CAREER_PATHS exactly.
- db.py — check how to connect to SQLite.

[TASK]
1. Read `config.py` and output the exact structure of `CANDIDATE_PROFILE` and `CAREER_PATHS`.
2. Check the schema:
   `sqlite3 jobs.db ".schema master_career_profile"`
3. Build one profile record using ONLY data actually present in `config.py`.
   - `profile_name`: from available data (or "Michał Kosiński" if present).
   - `headline` / `summary`: generate from fields that exist in CANDIDATE_PROFILE; do not invent missing content.
   - `target_roles`: from CAREER_PATHS.
   - `skills`: from CANDIDATE_PROFILE.
   - `achievements`: empty JSON list (to be filled in ETAP 4a).
   - Other available columns: fill only if corresponding data exists.
4. If `pdftotext` is available, extract 3–5 key phrases from ONE CV file in `dokumenty_cv` and use them as enrichment. Do not install any new packages.
5. Insert the record and verify:
   `SELECT * FROM master_career_profile;`

[DO NOT]
- Do not modify the table schema.
- Do not invent data missing from config.py.
- Do not reveal full CV text in the report; only report the number of inserted rows.

[STOP CONDITION]
If required fields cannot be matched to existing columns or CANDIDATE_PROFILE, stop and report.

[ACCEPTANCE CRITERIA]
Exactly 1 new row in `master_career_profile`, built only from available source data; existing offline tests still pass.

ETAP 2 — Applications table and integration with jobs
text

[CONTEXT]
Project directory: /home/debian/NEW_OpenToWork/NEW_OPENToWork
Table `jobs` exists with offers. Table `master_career_profile` now has 1 profile row (from ETAP 1).
We need an `applications` table representing the candidate's actual application.

[FILES TO READ]
- db.py (check jobs schema and existing functions)
- DOKUMENTACJA.md (if present, database section)

[TASK]
1. Check schema:
   `sqlite3 jobs.db ".schema jobs"`
2. Create table `applications` if it does not exist:
   `app_id INTEGER PRIMARY KEY AUTOINCREMENT`
   `job_id INTEGER NOT NULL`
   `profile_id INTEGER NOT NULL`
   `status TEXT DEFAULT 'DISCOVERED'`
   `applied_at TEXT`
   `cv_version_id INTEGER`
   `notes TEXT`
   `created_at TEXT`
   `updated_at TEXT`
   `FOREIGN KEY (job_id) REFERENCES jobs(id)`
   `FOREIGN KEY (profile_id) REFERENCES master_career_profile(id)`
3. Check whether `jobs` has a `classification` column. If it exists and its values are exactly:
   `Strong Fit`, `Good Fit`, `Weak Fit`, `Poor Fit`
   then map to initial application status:
   - Strong Fit → SHORTLISTED
   - Good Fit → READY
   - Weak Fit → DISCOVERED
   - Poor Fit → REJECTED
   If the values differ from these four, STOP and report the actual values instead of guessing.
4. Add to `db.py`:
   - `insert_application(job_id: int, profile_id: int = 1, status: str = 'DISCOVERED') -> int`
   - `list_applications(status: str = None) -> list[dict]`
5. Perform a manual test: insert one application for an existing `job_id` and verify:
   `SELECT * FROM applications;`
6. Update `DOKUMENTACJA.md` with the new table and functions.

[DO NOT]
- Do not modify tables `jobs`, `risk_factors`, or `master_career_profile`.
- Do not run main.py.
- Do not change any mapping beyond the one described.

[STOP CONDITION]
If the `classification` mapping is ambiguous, stop and report actual values.

[ACCEPTANCE CRITERIA]
`pytest` green; one test application row is present and correctly linked; new CRUD functions work.

ETAP 3a — Next Action Engine (build in isolation, no main.py integration)
text

[CONTEXT]
Project directory: /home/debian/NEW_OpenToWork/NEW_OPENToWork
Tables `jobs` and `applications` exist. We need a task engine for planning next steps.

[FILES TO READ]
- db.py (existing insert/list functions)
- application status values from ETAP 2 (DISCOVERED/SHORTLISTED/READY/REJECTED)

[TASK]
1. Create table `tasks` if not exists:
   `task_id INTEGER PRIMARY KEY AUTOINCREMENT`
   `job_id INTEGER NOT NULL`
   `application_id INTEGER NOT NULL`
   `description TEXT`
   `due_date TEXT`
   `status TEXT DEFAULT 'OPEN'`  -- OPEN/DONE/CANCELLED
   `priority TEXT DEFAULT 'MEDIUM'`
   `created_at TEXT`
   `FOREIGN KEY (job_id) REFERENCES jobs(id)`
   `FOREIGN KEY (application_id) REFERENCES applications(app_id)`
2. Add to `db.py`:
   - `insert_task(job_id, application_id, description, due_date, priority='MEDIUM') -> int`
   - `list_open_tasks() -> list[dict]`
   - `complete_task(task_id) -> bool`
3. Create new module `task_engine.py` with:
   `def generate_next_actions(job_id: int, application_id: int) -> list[dict]`
   Logic:
   - status DISCOVERED: ["Przygotuj CV dopasowane do oferty", "Sprawdź firmę"]
   - status SHORTLISTED: ["Wyślij aplikację w ciągu 48h", "Zanotuj follow-up za 7 dni"]
   - status READY: ["Przygotuj list motywacyjny"]
   - status REJECTED: []
   Each task dict should contain description and due_date (today + 7 days for follow-up items).
4. Do NOT import `task_engine.py` in `main.py` in this step.
5. Add offline tests for `generate_next_actions` for all four statuses.
6. Update `DOKUMENTACJA.md`.

[DO NOT]
- Do not modify main.py in this step.
- Do not send emails or notifications.
- Do not change existing DB tables.

[STOP CONDITION]
If the application status values are not exactly the expected four, stop and report.

[ACCEPTANCE CRITERIA]
`pytest` green; `task_engine.py` works standalone for all four statuses with expected outputs.

ETAP 3b — Integrate task_engine.py into main.py (minimal patch)
text

[CONTEXT]
Project directory: /home/debian/NEW_OpenToWork/NEW_OPENToWork
`task_engine.py` is implemented and tested in isolation (ETAP 3a accepted).
Now we integrate it into `main.py` only at the point where a new application is created.

[FILES TO READ]
- main.py (find where applications are inserted or where `insert_application` is called)
- task_engine.py
- db.py insert_task function

[TASK]
1. In `main.py`, after an application is created, call `generate_next_actions` and save each result via `insert_task`.
   Limit the change to the exact place where the application is created.
   Do not touch any other part of main.py.
2. Test on a small sample (1–2 records), NOT full cron run.
3. Verify tasks are created correctly:
   `SELECT * FROM tasks;`

[DO NOT]
- Do not modify .env, run_daily.sh, or cron.
- Do not refactor main.py beyond the minimal insertion point.

[STOP CONDITION]
If integration would require more than a few lines of change, stop and report.

[ACCEPTANCE CRITERIA]
`pytest` green; a small manual run of main.py creates expected tasks without changing existing behaviour for jobs/risk_factors.

ETAP 4a — Content Library (achievements from CV)
text

[CONTEXT]
Project directory: /home/debian/NEW_OpenToWork/NEW_OPENToWork
Table `content_library` exists with 0 rows.
Directory `dokumenty_cv` contains CV documents (PDF/DOCX).

[FILES TO READ]
- db.py (check content_library schema)
- one CV file from dokumenty_cv

[TASK]
1. Check schema:
   `sqlite3 jobs.db ".schema content_library"`
2. From ONE CV file, extract 3–5 concrete experience/achievement fragments.
3. For each fragment, insert a row with:
   - `content_type = 'achievement'`
   - `title` = short title of achievement
   - `description` = full description
   - `bullets` = JSON list (if column exists)
   - `keywords` = JSON list of relevant keywords
   - `status = 'APPROVED'`
   - Do NOT fill quality_score with an arbitrary number; leave it NULL unless required by schema.
4. Verify: `SELECT COUNT(*) FROM content_library;`
5. Update `DOKUMENTACJA.md`.

[DO NOT]
- Do not store the binary document in the database — only extracted text.
- Do not delete original CV files.
- Do not reveal full CV content in the report; only report the number of inserted rows.

[STOP CONDITION]
If content_library schema is missing required fields, stop and report.

[ACCEPTANCE CRITERIA]
3–5 rows in content_library with real content from the source file; pytest green.

ETAP 4b — CV Factory: first cv_versions record
text

[CONTEXT]
Project directory: /home/debian/NEW_OpenToWork/NEW_OPENToWork
Table `cv_versions` exists with 0 rows.
`master_career_profile` has 1 row (ETAP 1). `content_library` has data (ETAP 4a).

[FILES TO READ]
- db.py (check cv_versions schema)
- master_career_profile row
- content_library rows

[TASK]
1. Check schema:
   `sqlite3 jobs.db ".schema cv_versions"`
2. Create one CV version:
   - `cv_id = 'CV-0001'`
   - `job_id = NULL`
   - `profile_id = 1` (or the existing profile id)
   - `persona = 'GLOBAL'`
   - `version_number = 1`
   - `content_json` = JSON built from:
     - headline/summary from master_career_profile
     - achievements from content_library
   - `status = 'DRAFT'`
3. Verify: `SELECT COUNT(*) FROM cv_versions;`

[DO NOT]
- Do not modify master_career_profile or content_library in this step; only read and then write to cv_versions.

[STOP CONDITION]
If cv_versions schema lacks columns to store JSON, stop and report.

[ACCEPTANCE CRITERIA]
Exactly 1 row in cv_versions with valid parsable JSON; pytest green.

ETAP 5 — Funnel metrics and dashboard integration
text

[CONTEXT]
Project directory: /home/debian/NEW_OpenToWork/NEW_OPENToWork
`applications` and `tasks` exist and contain test data from previous stages.
We need to add process metrics to the dashboard.

[FILES TO READ]
- db.py
- generate_dashboard_data.py
- generate_report_html.py

[TASK]
1. Add to `db.py`:
   `def compute_funnel_metrics() -> dict`
   returning:
   - `total_jobs`
   - `total_applications`
   - `response_rate`
   - `interview_rate`
   - `offer_rate`
   - `acceptance_rate`
   For each metric, if the denominator is 0, return 0 for that metric — do not raise an error.
2. In `generate_dashboard_data.py`, add these metrics to the existing `"kpis"` section of the JSON.
3. In `generate_report_html.py`, add a KPI section showing the new metrics.
4. Run both generators and confirm no errors and valid JSON/HTML.
5. Update `DOKUMENTACJA.md`.

[DO NOT]
- Do not modify .env.
- Do not run main.py or run_daily.sh.
- Do not create new reporting files; modify the existing generators.

[STOP CONDITION]
If existing JSON/HTML structure cannot accommodate the new metrics without breaking old content, stop and report.

[ACCEPTANCE CRITERIA]
Generators run without errors and contain the new KPI fields with correct or zero values; pytest green.

ETAP 6 — End-to-end MVP integration and Definition of Done
text

[CONTEXT]
Project directory: /home/debian/NEW_OpenToWork/NEW_OPENToWork
All previous stages (0–5) have been accepted and committed individually by the operator.
All modules work in isolation and pass tests.

[FILES TO READ]
- main.py
- run_daily.sh (only for reference, do not execute)
- existing raport.html and dashboard_data.json from ETAP 0 (for comparison)
- DOKUMENTACJA.md

[TASK]
1. Run `main.py` on a COPY of the database, not the production `jobs.db`.
   Confirm the full cycle: fetch → score → applications → tasks → content → dashboard works end-to-end without errors.
2. Compare resulting `raport.html` and `dashboard_data.json` with the versions from before changes (ETAP 0).
   Confirm no existing functionality is lost (visual regression, not just unit tests).
3. List ALL files created or modified in ETAP 0–5.
4. Do NOT connect run_daily.sh/cron to the new behaviour; the operator will do that manually after review.

[DO NOT]
- Do not modify .env.
- Do not run run_daily.sh or cron.
- Do not attempt to fix previous stage code on the fly if a step fails; stop and report exactly which step failed.

[STOP CONDITION]
If any module from ETAP 0–5 fails in the full cycle, stop and report the exact failing step and error.

[ACCEPTANCE CRITERIA — DEFINITION OF DONE “MVP Career OS”]
- [ ] Full main.py cycle works end-to-end on a database copy without errors
- [ ] raport.html and dashboard_data.json contain new KPI sections without losing old content
- [ ] master_career_profile has at least one complete record
- [ ] applications correctly links to jobs and master_career_profile
- [ ] tasks are generated automatically for new applications (after manual 3b integration)
- [ ] content_library and cv_versions contain real data, not placeholders
- [ ] all tests (9 original + new from ETAP 1–5) pass
- [ ] .env, main.py except the explicit 3b patch, run_daily.sh, cron are untouched

After this step, the operator decides if and when to connect the new cycle to production cron. This is intentionally outside the agent's scope.
