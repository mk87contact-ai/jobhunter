# Target 9 — Path Dependency

**Verdict: CONFIRMED** — High confidence.

| Context | Verified behavior |
|---|---|
| App root / daily script | `run_daily.sh` changes directory, masking relative paths. |
| Repository parent | Export resolves a different parent `jobs.db` and seeks a workbook there; HTML output is written there. |
| Other directory | Export may create/open local `jobs.db` before workbook handling; report/log outputs are CWD-relative. |

`db.py`, `report.py`, and dashboard code use hard-coded app DB paths; export uses relative DB/workbook; HTML report uses absolute DB but relative output; `main.py` writes relative log.

**Affected files:** `db.py`, `main.py`, `report.py`, export/report/dashboard modules, `run_daily.sh`.

**Root cause / impact:** mixed hard-coded/relative policy can target wrong DB, create unintended DB, or misplace logs/reports.

**Recommended fix:** shared configured `Path` project root and safe open modes.

**Regression test:** temporary non-project CWD matrix asserts only canonical locations used.

