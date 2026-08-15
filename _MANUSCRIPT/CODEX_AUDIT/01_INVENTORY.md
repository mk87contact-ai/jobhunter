# Phase 1 — Discovery Inventory

**Audit mode:** discovery only. No application, scheduler, production script, database mutation, test execution, commit, or push was performed.

**Audit date:** 2026-08-14

## Confirmed roots

| Item | Confirmed path | Evidence | Status |
|---|---|---|---|
| Supplied workspace | `/home/debian/NEW_OpenToWork` | Current working directory verified. | Container/workspace; not a Git repository. |
| JobHunter Git repository / application root | `/home/debian/NEW_OpenToWork/NEW_OPENToWork` | `git rev-parse --show-toplevel`; matches `_MANUSCRIPT/CODEX_AUDIT_CONFIG.md` scope. | **Confirmed application root.** |

No `AGENTS.md` was present in the supplied workspace or the confirmed application root at discovery time.

## Architecture overview

JobHunter Career OS is a predominantly **Python CLI/data-pipeline** application. It fetches job offers, sends selected offer text to Groq for structured scoring, persists records in SQLite, then can generate Excel, HTML, and JSON reporting artifacts. There is no browser frontend or Python web framework in the verified runtime code.

```text
run_daily.sh / documented cron
  -> main.py
     -> fetchers.py (Adzuna, RemoteOK, Remotive; local stub)
     -> scorer.py (Groq) -> validator.py
     -> db.py + risk_scorer.py + task_engine.py -> jobs.db
  -> export_to_excel.py -> Personalizacja_CV.xlsx
  -> generate_report_html.py -> raport.html
  -> generate_dashboard_data.py -> dashboard_data.json
```

The diagram describes code and documentation only; the pipeline was not run.

## Inventory

“Source of truth” means the artifact authoritative for the described runtime behavior or data. “Derived” means a generated output. “Historical” and “reference” artifacts must not be treated as active runtime source.

| Path | Type | Role | Relevance | Source-of-truth status |
|---|---|---|---|---|
| `requirements.txt` | Python dependency manifest | Declares core runtime dependencies: `requests`, `python-dotenv`, `google-genai`, `jsonschema`, `urllib3`. | High; dependency baseline. | Source for declared dependencies; incomplete for imports such as `openpyxl`, `pypdf`, and `python-docx`. |
| `.env` | Local environment configuration | Contains runtime secrets/settings. | Critical security artifact. | Runtime source, **not read/reported** to avoid secret exposure. |
| `.env.example`, `.env-1.example` … `.env-4.example` | Example configuration | Documents variable names and configuration variants. | High. | Reference only; `config.py` and deployed `.env` control runtime. |
| `config.py` | Python configuration module | Loads environment and holds candidate/search/API/rate-limit configuration. | Critical; imports have process-wide effect. | Active runtime configuration source. |
| `main.py` | Python CLI entry point | Production ingest/analyse/persist pipeline; invokes locks, fetchers, scorer, risk scoring, applications, and tasks. | Critical; mutates DB and logs. | Active primary entry point. |
| `db.py` | Python SQLite data-access module | Raw `sqlite3` queries for job, risk, application, task, and Career OS data. | Critical persistence boundary. | Active primary DB access layer. |
| `fetchers.py` | Python integration module | Fetches and filters job listings from Adzuna, RemoteOK, Remotive; contains RockAndWorkLocal stub. | Critical external-input boundary. | Active runtime source. |
| `scorer.py` | Python integration/scoring module | Groq chat-completions client; JSON schema validation/retry/rate limit. | Critical external/AI boundary. | Active runtime source. |
| `validator.py` | Python validation module | Validates and normalizes AI analysis, supplies fallback. | High. | Active runtime source. |
| `risk_scorer.py` | Python domain module | Calculates job risk factors. | High. | Active runtime source. |
| `rate_limiter.py` | Python utility | Groq request spacing. | High. | Active runtime source. |
| `task_engine.py` | Python domain module | Generates next actions from application status. | High. | Active runtime source. |
| `content_library.py` | Python domain/data module | CRUD/search and quality scoring for reusable content. | High; Career OS extension. | Active code, dependent on DB schema already present. |
| `cv_factory.py` | Python domain/data module | Builds and stores CV-version records. | High; Career OS extension. | Active code, dependent on DB schema already present. |
| `personal_brand.py` | Python domain/data module | Drafts posts/comments and plans publications in SQLite. | High; Career OS extension. | Active code, dependent on DB schema already present. |
| `backfill_risk.py` | Python maintenance CLI | Re-scores existing job records. | High mutation risk. | Operational entry point; do not run in audit mode. |
| `backup_procedure.py` | Python maintenance CLI | Database backup/verification procedure. | High operational relevance. | Operational utility; not run. |
| `report.py` | Python reporting CLI | Queries `jobs.db` and prints a score/time-window report. | Medium. | Secondary entry point; read-only DB intent. |
| `export_to_excel.py` | Python reporting/export CLI | Reads SQLite and updates `Personalizacja_CV.xlsx`. | High mutation risk to workbook. | Secondary entry point; do not run in audit mode. |
| `generate_report_html.py` | Python reporting CLI | Reads SQLite and writes `raport.html`. | Medium. | Secondary entry point; do not run in audit mode. |
| `generate_dashboard_data.py` | Python reporting CLI | Reads SQLite and writes `dashboard_data.json`. | Medium. | Secondary entry point; do not run in audit mode. |
| `create_excel.py`, `setup_jobhunter_sheet.py`, `update_excel.py` | Python spreadsheet utilities | Create/setup/update Excel workbooks. | Medium; write artifacts. | Manual utilities, not runtime pipeline authority. |
| `analyze_cvs_groq.py`, `extract_cvs.py` | Python document utilities | Extract PDF/DOCX content; former calls Groq. | Medium; sensitive personal document boundary. | Manual utilities. |
| `jobhunter_system_audit.py` | Python audit utility | Static inventory, SQLite, and workbook inspection; produces reports. | Medium. | Existing audit tooling; not run because it may write artifacts. |
| `scripts/benchmark_live.py` | Python live integration benchmark | Sends fixtures to AI provider. | High external/API cost risk. | Manual integration test; unsafe for offline audit. |
| `run_daily.sh` | Shell automation | Locks, runs ingest and exports, then stages/commits Git changes. | Critical automation and mutation risk. | Active automation script; explicitly not run. |
| `search_api.sh` | Shell utility | Searches a specified file for API-key-like lines. | Security-sensitive utility. | Manual utility; not authoritative configuration. |
| `install.sh`, `pitail-cockpit.py`, `pitail-cockpit.service` | Shell/Python/systemd companion tooling | Raspberry Pi telemetry cockpit; installer modifies OS, service runs as root. | Out of JobHunter core; high host-security risk. | Separate companion subsystem, not JobHunter runtime. |
| `install_jobhunter.sh` | Shell scaffold | Placeholder installer. | Low/medium; not a functional installer. | Reference/scaffold only. |
| `jobs.db` | SQLite database | Live operational data and all verified tables. | Critical data asset. | **Primary data source of truth.** |
| `jobs_backup_before_schema.db`, `jobs_backup_before_risk_engine.db`, `jobs_backup_before_phase1.db` | SQLite backups | Point-in-time backup copies. | High recovery relevance. | Historical backups; not active source. |
| `Personalizacja_CV.xlsx`, `JobHunter_Dashboard.xlsx` | Excel workbooks | User-facing CV personalization/dashboard artifacts. | High business relevance. | Derived/interactive artifacts; not canonical DB source. |
| `dashboard_data.json`, `raport.html` | Generated data/report | Dashboard/report outputs. | Medium. | Derived artifacts. |
| `tests/test_offline.py`, `tests/test_tasks.py` | Pytest unit tests | Offline validation of URL/hash/validation/rate-limit and task action logic. | High test baseline. | Test source. |
| `tests/test_new_modules.py` | Pytest integration-style test | Clones production schema into `test_jobs.db`, then mutates it. | High; unsafe under this audit’s no-DB-mutation rule. | Test source, not safe in current mode. |
| `tests/test_offers.json` | JSON fixture | Offers used by live benchmark. | Medium. | Test fixture. |
| `README.md`, `docs/*.md` | Product/developer documentation | Setup, user guide, API/data dictionary references. | High reference value. | Documentation; code/DB supersede discrepancies. |
| `AUDIT.md`, `AUDIT_REPORT.md`, `SYSTEM_AUDIT_REPORT.md`, `SYSTEM_AUDIT_REPORT.json`, `URUCHOM_AUDYT.md`, `FINAL_REPORT.md`, `DOKUMENTACJA.md`, `ANALIZA_EKSPERCKA.md` | Prior audit/operational documents | Existing assessments and status notes. | High audit context. | Historical/reference evidence; must be revalidated. |
| `_MANUSCRIPT/` | Documentation/manuscript tree | Source register, evidence matrix, backlog, chapter copies. | High audit context. | Documentation. This report is the only Phase 1 artifact added here. |
| `ver. 1.0/` | Archived prior code | Earlier implementation. | Low for active behavior. | Historical; excluded by audit configuration. |
| `backup/`, `archiwum/`, `venv/`, `Obrazy/`, `dokumenty_cv/`, `.git/`, `.pytest_cache/` | Excluded/support directories | Backups, archives, virtual environment, personal documents, VCS/cache. | Context/security/recovery relevance. | Not active source for this Phase 1 inventory, per audit exclusions. |

## Stack and module boundaries

| Area | Confirmed implementation |
|---|---|
| Primary language | Python 3 (exact interpreter version not established). |
| Framework | No web framework detected. CLI scripts and standard library orchestration. |
| Networking | `requests` with `urllib3` retry adapter. |
| Configuration | `python-dotenv`; `JOBHUNTER_ENV` can point to an alternate environment file. |
| AI validation | `jsonschema`. |
| Data storage | SQLite via Python’s `sqlite3`; JSON encoded into selected text columns. |
| Spreadsheet/document helpers | `openpyxl`, `pypdf`, `python-docx` are imported but not fully declared in `requirements.txt`. |
| UI/frontend | No JobHunter browser/mobile frontend detected. Excel workbooks, HTML report, and JSON dashboard data are output/presentation artifacts. |
| Separate UI companion | `pitail-cockpit.py` uses `pygame`/`psutil` and a root systemd service; it is unrelated to core JobHunter flow. |

## Database assets and access layer

`jobs.db` is SQLite (405,504 bytes at discovery). The verified schema includes:

- `jobs`, `risk_factors`
- `content_library`, `master_career_profile`, `cv_versions`
- `personal_brand_posts`, `publication_calendar`, `network_contacts`
- `applications`, `tasks`

`db.py` is the principal data-access layer, using direct SQL and `sqlite3.connect`. Reporting/export modules also open SQLite connections directly. The application sets `DB_PATH` to the absolute production location; `export_to_excel.py` instead uses relative `jobs.db`.

Read-only schema inspection was performed with `sqlite3 -readonly`; neither schema nor records were changed.

## External integrations and authentication

| Integration | Implementation status | Authentication |
|---|---|---|
| Adzuna Jobs API | Implemented in `fetchers.py`. | `ADZUNA_APP_ID` and `ADZUNA_APP_KEY` from environment. |
| RemoteOK API | Implemented in `fetchers.py`. | No credential shown. |
| Remotive API | Implemented in `fetchers.py`. | No credential shown. |
| Groq chat completions | Implemented in `scorer.py` and CV analysis utility. | Bearer API key from `GROQ_API_KEY`. |
| Gemini | Configured variables and dependency present; active `scorer.py` rejects any provider except Groq. | `GEMINI_API_KEY` configuration exists but live scoring path is not implemented. |
| LinkedIn OAuth / HRIS | Described only in `integrations_notes.md`. | Proposed OAuth/token handling; no runtime client or authorization flow found. |
| Termux notifications | Optional subprocess call from `main.py`. | Local command; no authorization component found. |

There is **no implemented end-user authentication or authorization layer** in the discovered application. API credentials are environment-based. LinkedIn/HRIS OAuth is design documentation, not verified executable behavior.

## Background jobs and shell automation

`run_daily.sh` is the active automation definition: it uses `flock`, invokes `main.py`, Excel/HTML/JSON generation, and conditionally performs `git add -A` and `git commit`. Documentation states two cron schedules (`08:00` and `20:00`), but the installed user/system crontab was not inspected or executed, so deployment of those schedules is **unverified**.

The separate `pitail-cockpit.service` is a root-run systemd unit for the unrelated cockpit subsystem. `install.sh` performs privileged host changes and is outside JobHunter runtime scope.

## Tests and safe commands

Pytest is the detected test framework. No test command was executed in this phase.

Safe candidate command for a later test-authorized phase (run from application root) is:

```bash
PYTHONDONTWRITEBYTECODE=1 pytest -p no:cacheprovider tests/test_offline.py tests/test_tasks.py -v
```

It uses only the offline unit tests, though `test_offline.py` intentionally waits about six seconds for rate-limiter behavior. Do **not** run `tests/test_new_modules.py` in a strict no-write phase: its fixture deletes and creates `test_jobs.db` and copies the production schema. Do not run `scripts/benchmark_live.py`: it calls the configured AI provider.

## Configuration inventory (names only)

Example configuration files document: `ADZUNA_APP_ID`, `ADZUNA_APP_KEY`, `ADZUNA_CATEGORY`, `ADZUNA_COUNTRY`, `FREE_TIER_ONLY`, `GEMINI_API_KEY`, `GEMINI_MODEL`, `GEMINI_RPM_LIMIT`, `MY_LOCATION`, and `URL_STRIP_PARAMS`.

`config.py` additionally consumes `JOBHUNTER_ENV`, `AI_PROVIDER`, `GROQ_API_KEY`, `GROQ_MODEL`, `GROQ_RPM_LIMIT`, and `MAX_OFFERS_PER_RUN`. No values from `.env` were inspected or included.

## Highest-risk areas for subsequent audit phases

1. **Persistence/schema drift:** `db.py:init_db()` visibly creates only `jobs` and a reduced `risk_factors` schema, while live DB and Career OS modules depend on additional tables/columns. Establish migrations/schema ownership before behavioral changes.
2. **Configuration/provider drift:** `config.py` supports Gemini defaults, but `scorer.py` only supports Groq; `requirements.txt` includes `google-genai` despite no active Gemini scoring client.
3. **Automation blast radius:** `run_daily.sh` mutates database, Excel/HTML/JSON outputs, log files, and Git history in one run.
4. **Database/API boundary:** direct SQLite access is distributed across modules and an unrestricted `execute_query()` helper exists; audit transactional behavior, foreign-key enforcement, path consistency, and error handling.
5. **Secrets and personal data:** `.env`, candidate profile, CV/documents, job descriptions, and API payloads need dedicated exposure/retention review. No secret values were accessed here.
6. **Dependency reproducibility:** imports for spreadsheet/PDF/DOCX tooling are absent from the declared requirements; no lockfile is present.
7. **Companion privileged tooling:** `install.sh` and the root `pitail-cockpit.service` make OS/network changes unrelated to JobHunter and should be isolated from core deployment review.

## Suggested next audit phases

1. Static code and import/interface consistency audit.
2. Read-only database schema, migration provenance, integrity, and data-quality audit.
3. Configuration/secrets and external-integration security audit.
4. Test execution in an explicitly authorized isolated test environment.
5. Shell automation, scheduling, reporting artifact, and deployment audit.

