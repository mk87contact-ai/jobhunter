# Target 7 — Daily Pipeline Atomicity

**Verdict: CONFIRMED** — High confidence.

`run_daily.sh` runs and commits database work in `main.py`, then export, HTML, and JSON generation. It invokes no backup procedure. Output writers save directly to final paths (`wb.save`, `open(..., "w")`, `json.dump`), without staging/atomic replacement. A post-ingestion failure exits without DB rollback, run manifest, checkpoint, or recovery action.

**Affected files:** `run_daily.sh`, `main.py`, `export_to_excel.py`, `generate_report_html.py`, `generate_dashboard_data.py`, `backup_procedure.py`.

**Root cause / impact:** shell sequencing coordinates heterogeneous writes but does not provide an all-or-nothing run; DB can be current while reports are stale/missing/partial.

**Recommended fix:** define recovery semantics, stage outputs and atomically replace them, add a run manifest/checkpoint policy.

**Regression test:** controlled stage failures in isolated workspace preserve a documented consistent/recoverable state.

