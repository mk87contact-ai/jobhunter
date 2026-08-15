# Target 5 — Dependency Completeness

**Verdict: CONFIRMED** — High confidence.

`run_daily.sh` always invokes `export_to_excel.py` after successful ingest. That module imports `openpyxl` at import time. `requirements.txt` lacks `openpyxl`; no pyproject, lockfile, Docker configuration, or alternate dependency manifest was found.

A clean environment built from the documented `pip install -r requirements.txt` cannot be relied upon to import the mandatory export stage. The same manifest also omits test and optional document utility dependencies; the registered P1 is mandatory `openpyxl`.

**Affected files:** `requirements.txt`, `export_to_excel.py`, `run_daily.sh`, install documentation.

**Root cause / impact:** dependency manifest drift can fail the daily workflow after DB mutation.

**Recommended fix:** declare/pin runtime dependencies, separate test/optional groups, add clean-install import smoke test.

**Regression test:** isolated venv created solely from production requirements imports all daily-stage modules.

