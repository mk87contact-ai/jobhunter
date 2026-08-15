# Phase 2E — Test Audit

**Execution:** no tests were run. This remains a strict read-only audit.

## Test inventory

| Test | Coverage | Side effects / suitability |
|---|---|---|
| `tests/test_offline.py` | URL normalization/hash, score classification, validator fallback/correct data, Groq rate limiter. | Offline and DB-free; one test deliberately sleeps about six seconds. Candidate safe suite. |
| `tests/test_tasks.py` | Generated action count/descriptions for four statuses. | Offline and DB-free. Candidate safe suite. |
| `tests/test_new_modules.py` | Content library, CV generation, personal-brand operations. | **Unsafe in this phase:** deletes/creates `test_jobs.db`, copies live schema, and performs inserts/updates. |
| `scripts/benchmark_live.py` | AI response validity using fixture offers. | **Unsafe:** invokes external AI API and sleeps between calls. |

## Safe candidate command for a test-authorized phase

```bash
PYTHONDONTWRITEBYTECODE=1 pytest -p no:cacheprovider tests/test_offline.py tests/test_tasks.py -v
```

Do not run it in the present phase without explicit authorization to execute tests. `pytest` is not declared in `requirements.txt`; earlier audit documentation also reports it absent from the project virtual environment.

## Coverage gaps relevant to registered defects

- No test covers fresh-database bootstrap or schema migration compatibility (BUG-001).
- No test verifies that the updated-offer flow preserves prior scored fields (BUG-002).
- No test parametrizes `AI_PROVIDER` for Gemini/Groq compatibility or asserts fail-closed behavior (BUG-003).
- No test covers `run_daily.sh` path, generated-artifact atomicity, or Git staging scope (BUG-004, BUG-007, BUG-009).
- No test asserts required runtime dependencies/installability (BUG-005).
- No test verifies foreign-key enforcement or database state constraints (BUG-006).
- No test asserts a failed CV insert is surfaced to the caller (BUG-008).
- No test validates/sanitizes report URLs before HTML output (BUG-010).

## Recommended regression suites after remediation is authorized

1. Isolated temporary SQLite bootstrap/migration test, including every runtime table/column.
2. Updated-job fixture that asserts original analysis is retained or deliberately re-analysed.
3. Provider matrix with Gemini explicitly unsupported/fail-closed or implemented mock client.
4. Temporary-directory export/report tests and shell-level staging allow-list test using a disposable Git repository.
5. CV database failure/collision tests, foreign-key/state constraint tests, and hostile-URL HTML-output test.

