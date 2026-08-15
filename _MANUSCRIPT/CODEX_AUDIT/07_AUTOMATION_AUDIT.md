# Phase 2D — Automation Audit

**Mode:** static/read-only. `run_daily.sh`, cron, `main.py`, and services were not executed.

## Verified daily sequence

`run_daily.sh` changes to the hard-coded project directory, takes an advisory `flock` on `/tmp/jobhunter_cron.lock`, then launches:

1. `main.py` — writes `jobs.db`, risk records, applications/tasks, and `system.log`.
2. `export_to_excel.py` — writes `JobHunter_Dashboard.xlsx`.
3. `generate_report_html.py` — writes `raport.html`.
4. `generate_dashboard_data.py` — writes `dashboard_data.json`.
5. Conditional `git add -A` and `git commit`.

The script checks each process exit status. It does not use a transaction/snapshot across database and generated files. Documentation declares cron invocations at 08:00 and 20:00, but no installed crontab was read, so deployment remains unverified.

### FINDING-ID: BUG-004

| Field | Detail |
|---|---|
| Severity | P1 |
| Status | **CONFIRMED** |
| File / symbol | `run_daily.sh` lines 69–73 |
| Evidence | On any dirty worktree, the script executes `git add -A` then commits. `.gitignore` does not ignore `_MANUSCRIPT/`, `docs/`, or SQLite WAL/SHM files; all are currently untracked in the worktree. |
| Root cause | Git mutation scope is the entire worktree rather than a generated-artifact allow-list. |
| Impact | Scheduled automation can commit unrelated user work, audit documents, documentation, and transient SQLite journal files into project history. |
| Confidence | High |
| Verification method | Static shell/Git-ignore comparison and read-only `git status --short`. |

### FINDING-ID: BUG-007

| Field | Detail |
|---|---|
| Severity | P2 |
| Status | **CONFIRMED** |
| File / symbol | `run_daily.sh` lines 24–81; output generators |
| Evidence | Database ingestion completes before Excel/HTML/JSON stages. A later stage failure exits without rollback or compensating action; writers save directly to final paths (`wb.save`, `open(..., "w")`, `json.dump`). |
| Root cause | Multi-artifact workflow has no transaction boundary, staging paths, or manifest of a consistent run. |
| Impact | Partial failures leave current DB data with stale/missing/corrupted generated artifacts. Re-running is only partly idempotent (Excel de-duplicates raw URLs; other output overwrites). |
| Confidence | High |
| Verification method | Static sequence and file-write analysis. |

### FINDING-ID: BUG-009

| Field | Detail |
|---|---|
| Severity | P2 |
| Status | **CONFIRMED** |
| File / symbol | `run_daily.sh`; `export_to_excel.py`; `generate_report_html.py` |
| Evidence | The automation's `cd` masks relative path dependencies in export/report scripts; those scripts have no independent root resolution. |
| Root cause | Invocation context is an implicit dependency. |
| Impact | Manual or alternate scheduler execution can target unintended inputs/outputs or fail. |
| Confidence | High |
| Verification method | Static path flow comparison. |

## Concurrency and recovery

- The shell-level `flock` prevents concurrent daily scripts that honor the same lock. `main.py` uses a second lock, reducing overlap with direct main invocation.
- Lock files are in `/tmp`; they are advisory and process-scoped, which is appropriate for the scripted paths but does not protect arbitrary direct database writers.
- Failure logs are appended to `cron_daily.log`; no alerting/escalation, checkpointing, retry queue, backup-before-write, or recovery routine is invoked by the daily script.
- `install.sh` and `pitail-cockpit.service` are unrelated privileged companion tooling, not part of JobHunter daily automation.

