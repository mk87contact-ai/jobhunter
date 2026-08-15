# Phase 2C — Configuration and Integration Audit

**Mode:** static/read-only. `.env` values were not read; no credentials are reproduced here.

## Integration posture

| Integration | Static result |
|---|---|
| Adzuna | Credentialed request, 15-second timeout, session retry for 429/5xx, manual 429 handling. |
| RemoteOK / Remotive | 15-second timeout; parser and per-source failure isolation. |
| Groq | 30-second timeout, three attempts, rate limiter, JSON-schema validation, fallback result. |
| Gemini | Variables and `google-genai` dependency remain configured; active scorer has no Gemini implementation. |

### FINDING-ID: BUG-003

| Field | Detail |
|---|---|
| Severity | P1 |
| Status | **CONFIRMED** |
| File / symbol | `config.py`, `main.py`, `scorer.py` |
| Evidence | `AI_PROVIDER` defaults to `gemini`; `main.py` validates Gemini; `scorer.analyze_job()` rejects it and returns an error fallback. README prescribes Groq, while `ANALIZA_EKSPERCKA.md` still claims Groq/Gemini analysis. |
| Root cause | Configuration, documentation, declared dependency, and implementation are not aligned. |
| Impact | Valid-looking Gemini configuration produces persistent false `Poor Fit` records instead of failing closed before database mutation. |
| Confidence | High |
| Verification method | Static branch trace and documentation comparison. |

### FINDING-ID: BUG-010

| Field | Detail |
|---|---|
| Severity | P2 |
| Status | **CONFIRMED** |
| File / symbol | `generate_report_html.py` — HTML row construction around line 229 |
| Evidence | Source-derived title/company/location and next action are HTML-escaped, but source-derived `j["url"]` is interpolated directly into an `href` attribute. |
| Root cause | Incomplete output encoding and no URL-scheme validation. |
| Impact | A malicious or malformed listing URL can inject markup/attributes or a dangerous scheme into the locally generated report when opened in a browser. |
| Confidence | High |
| Verification method | Static HTML-context review. |

## Error, timeout, retry, and fallback assessment

- Fetchers use a shared `requests.Session`, 15-second timeout, retry adapter for 429/500/502/503/504, and local exception handling. `fetch_all()` catches source-level failures and continues, preventing immediate pipeline termination but allowing partial collection without a run-level degraded-status signal.
- The scorer uses a 30-second timeout, retry/backoff, response schema validation, and a fallback record. Network/API failure therefore does not corrupt an already-written job record; however, fallback analysis is subsequently considered a valid record by `main.py` and can be stored as score 0 / `Poor Fit`.
- No API credential is explicitly logged in the inspected code. Groq response error text is logged up to 200 characters, and raw exception strings are logged for fetch failures; retention/redaction controls for potentially sensitive provider or job text are absent. This is a verification area rather than a confirmed credential disclosure.
- `fetchers.py` imports but does not use `MAX_ADZUNA_QUERY_WORDS`; its request uses all broad keywords. The effect against actual Adzuna query limits requires provider/API verification.

### FINDING-ID: BUG-005

| Field | Detail |
|---|---|
| Severity | P1 |
| Status | **CONFIRMED** |
| File / symbol | `requirements.txt`; `export_to_excel.py`; `run_daily.sh` |
| Evidence | `openpyxl` is imported by a mandatory daily-pipeline stage but not declared in requirements. Other non-core utilities additionally import `pypdf` and `docx` without declarations. |
| Root cause | Dependency manifest drift. |
| Impact | A documented clean install can fail after network/DB processing, producing inconsistent operational outputs. |
| Confidence | High |
| Verification method | Static manifest/import comparison. |

