# Phase 2F — Confirmed Bug Register

All entries are supported by static source inspection and, where relevant, read-only SQLite/Git metadata queries. No changes or runtime tests were performed.

| BUG-ID | Severity | Status | Category | File / symbol | Evidence and impact | Recommended fix | Regression test |
|---|---|---|---|---|---|---|---|
| BUG-001 | P1 | **CONFIRMED** | Schema/migration | `db.py:init_db` | Bootstrap omits live tables/columns used by writers; fresh/recovered DBs fail runtime writes. | Establish versioned, idempotent migrations and one schema authority. | Start from empty/each supported backup and assert full schema + first pipeline write. |
| BUG-002 | P1 | **CONFIRMED** | Data integrity | `main.py` updated branch; `db.py:upsert_job` | Raw refreshed offer overwrites existing analysed fields with null/default values. | Separate raw-refresh update from analysed-record update, or reanalyse atomically. | Seed analysed job, refresh changed description, assert intended analysis policy. |
| BUG-003 | P1 | **CONFIRMED** | Configuration/integration | `config.py`; `main.py`; `scorer.py` | Gemini is default/validated but not implemented by scorer; fallback can be persisted as a real poor score. | Align default/docs/requirements with supported providers; fail before writes when unsupported. | Provider matrix for Groq, Gemini, unset, and invalid provider. |
| BUG-004 | P1 | **CONFIRMED** | Automation/source control | `run_daily.sh` Git block | `git add -A` stages unrelated files; present untracked docs and SQLite journals demonstrate scope. | Remove auto-commit or stage explicit generated allow-list only. | Disposable dirty repo asserting unrelated files never enter index/commit. |
| BUG-005 | P1 | **CONFIRMED** | Dependency/deployment | `requirements.txt`; daily export | Mandatory `openpyxl` import is undeclared, so documented clean install can fail after DB mutation. | Declare/pin all runtime and test dependencies; install-test in clean environment. | Fresh venv install followed by import smoke test for daily stages. |
| BUG-006 | P2 | **CONFIRMED** | Database integrity | `db.py` connections; SQLite PRAGMA | FKs are declared but enforcement is off; state/duplicate business constraints are absent. | Enable FKs per connection and add appropriate unique/check constraints via migration. | Assert orphan/invalid-state writes fail in isolated DB. |
| BUG-007 | P2 | **CONFIRMED** | Automation/reliability | `run_daily.sh`; output writers | DB and artifacts are not transactionally coordinated; direct final-file writes permit stale/partial outputs. | Use staged outputs, atomic rename, run manifest, and recovery policy. | Inject stage failures and assert known consistent state/recovery result. |
| BUG-008 | P2 | **CONFIRMED** | Persistence contract | `cv_factory.generate_cv` | Ignores failed INSERT and returns success; second-resolution unique IDs can collide. | Check write result; return/raise failure; use collision-safe ID. | Force insert failure/collision and assert no false success or usage increment. |
| BUG-009 | P2 | **CONFIRMED** | Path handling | `db.py`; export/report modules | Mixed absolute and CWD-relative paths make direct invocation target-dependent. | Resolve all paths from one configured project root. | Invoke from a temporary non-project CWD and assert canonical locations used. |
| BUG-010 | P2 | **CONFIRMED** | Output security | `generate_report_html.py` | Source URL is put in `href` without attribute escaping or scheme validation. | Validate http/https URLs and attribute-escape output. | Render malicious quote/javascript URL and assert inert/escaped HTML. |

## Detailed required fields

For every entry above: **root cause** is summarized in the Evidence/impact column; **confidence** is High; **verification method** is static source inspection plus the applicable read-only schema, metadata, or worktree query. No entry is speculative.

## Severity totals

| P0 | P1 | P2 | P3 |
|---:|---:|---:|---:|
| 0 | 5 | 5 | 0 |

