# Phase 2A — Static Code Consistency

**Mode:** read-only. All 29 in-scope Python files parsed successfully with `ast`; no application modules, tests, or production commands were executed.

## Confirmed findings

### FINDING-ID: BUG-001

| Field | Detail |
|---|---|
| Severity | P1 |
| Status | **CONFIRMED** |
| File / symbol | `db.py` — `init_db`, `upsert_risk_factors`, `insert_application`, `insert_task` |
| Evidence | `init_db()` creates only `jobs` and a 12-column `risk_factors` table (lines 28–79). `upsert_risk_factors()` inserts `risk_engine_version` and `risk_scored_at` (lines 91–101); application/task writers use tables never created by `init_db()` (lines 288–337). |
| Root cause | No authoritative migration/bootstrap mechanism for the evolved Career OS schema. |
| Impact | A fresh deployment initializes an incomplete schema. Risk upserts and Career OS writes then fail; several callers return or ignore failure results. |
| Confidence | High |
| Verification method | Static SQL comparison against `init_db()` and read-only live schema inspection. |

### FINDING-ID: BUG-002

| Field | Detail |
|---|---|
| Severity | P1 |
| Status | **CONFIRMED** |
| File / symbol | `main.py` — updated-offer branch (lines 182–192); `db.py` — `upsert_job` (lines 197–228) |
| Evidence | The branch calls `upsert_job(job_id, job)` with the raw fetch object. `upsert_job()` writes score, classification, confidence, ATS keywords, company report, key factors, and analysis version from that raw object, whose fields are absent and therefore resolve to `None`, empty values, or defaults. |
| Root cause | “Content refresh” and “full analysed-record update” share one destructive update contract. |
| Impact | A changed duplicate can erase its prior AI analysis and replace it with unanalysed/null values, contradicting the in-code comment that existing data should be preserved. |
| Confidence | High |
| Verification method | Data-flow trace from all fetcher return shapes to `upsert_job` parameter access. |

### FINDING-ID: BUG-003

| Field | Detail |
|---|---|
| Severity | P1 |
| Status | **CONFIRMED** |
| File / symbol | `config.py` lines 47–52; `main.py` lines 107–124; `scorer.py` lines 107–116 |
| Evidence | Configuration defaults `AI_PROVIDER` to `gemini`, and `main.py` accepts Gemini credentials/model. `scorer.py` immediately returns fallback analysis unless provider is exactly `groq`; it contains no Gemini client path. |
| Root cause | Stale multi-provider configuration/entry-point validation after scorer implementation became Groq-only. |
| Impact | A Gemini-configured run can pass `main.py` validation then classify every fetched offer via fallback as `Poor Fit` (score 0), persisting misleading results. With no environment override, the default is unusable by the active scorer. |
| Confidence | High |
| Verification method | Static branch trace; README documents `AI_PROVIDER=groq`, while `config.py` defaults to Gemini. |

### FINDING-ID: BUG-005

| Field | Detail |
|---|---|
| Severity | P1 |
| Status | **CONFIRMED** |
| File / symbol | `requirements.txt`; `export_to_excel.py` lines 1–2; `run_daily.sh` lines 42–49 |
| Evidence | The documented install manifest does not declare `openpyxl`; daily automation always invokes `export_to_excel.py`, which imports it. |
| Root cause | Dependency manifest was not maintained with the export feature. |
| Impact | A clean environment built from the documented requirements can fail after ingestion, leaving database changes completed but Excel/HTML/JSON outputs and daily completion absent. |
| Confidence | High |
| Verification method | Static manifest/import/pipeline comparison. |

### FINDING-ID: BUG-008

| Field | Detail |
|---|---|
| Severity | P2 |
| Status | **CONFIRMED** |
| File / symbol | `cv_factory.py` — `generate_cv` lines 100–140 |
| Evidence | The function creates a timestamp-to-the-second unique `cv_id`, calls `db.execute_query(query, params)` without checking its Boolean result, increments content usage, and returns `cv_data` regardless of whether the `cv_versions` insert failed. |
| Root cause | Persistence result is not part of the function contract; identifier generation has insufficient collision resistance for concurrent/repeated calls. |
| Impact | Callers can receive an apparent successful CV draft that has no persisted version; content usage can be incremented despite failed CV storage. |
| Confidence | High |
| Verification method | Static control-flow inspection and live schema confirmation that `cv_id` is unique. |

### FINDING-ID: BUG-009

| Field | Detail |
|---|---|
| Severity | P2 |
| Status | **CONFIRMED** |
| File / symbol | `db.py` line 11; `export_to_excel.py` lines 11–13; `generate_report_html.py` lines 11–12 |
| Evidence | Core DB access uses an absolute production path, while Excel DB/workbook and HTML output paths are relative to the process working directory. `run_daily.sh` happens to `cd` first, but direct documented/interactive invocation does not enforce that context. |
| Root cause | Mixed path-resolution policy. |
| Impact | Reporting/export can read a different `jobs.db`, fail to find a workbook, or write outputs to an unexpected directory when invoked outside the application root. |
| Confidence | High |
| Verification method | Static path comparison. |

## Additional verified consistency observations

- `main.py` applies its local `TokenBucket` using `GEMINI_RPM_LIMIT` even for Groq, while `scorer.py` separately applies `GROQ_RPM_LIMIT`. This is stale configuration coupling; it is not separately registered because it primarily changes throughput, not correctness.
- The `db.py` generic `execute_query()` commits any supplied SQL. Current internal callers use fixed SQL or a field allow-list, but the API should not be exposed beyond trusted internal code without a narrower contract.
- `fetchers.py` has timeouts and retry configuration. Fetcher failures are isolated by `fetch_all()`, so external failure does not itself crash the process; partial source loss is possible and is covered in the integration audit.
- No async code was found; async/sync mismatch does not apply.

