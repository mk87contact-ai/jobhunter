# Final Repair Backlog

Only Phase 3 **CONFIRMED** findings are included. This document does not authorize repairs.

## Recommended execution order

`TASK-001, TASK-002, TASK-003, TASK-004, TASK-005, TASK-006, TASK-007, TASK-008, TASK-009, TASK-010`

### TASK-001 — Preserve analysis during raw refresh

**Source-bug-ID / severity:** BUG-002 / P1. **Objective:** prevent raw updates from erasing analysis. **Current state/root cause:** updated branch passes fetcher data to full `upsert_job`. **Scope:** split refresh and analysed update contracts. **Out of scope:** historical repair/re-scoring policy. **Files to inspect:** `main.py`, `db.py`, `fetchers.py`, tests. **Likely files to change:** `main.py`, `db.py`, tests. **Expected behavior:** changed listing retains analysis or undergoes complete reanalysis. **Acceptance criteria:** no raw refresh writes null/default analysis columns. **Regression test:** seeded changed-offer preservation test. **Risk:** high data loss. **Dependencies:** TASK-002 schema contract. **Evidence:** `12_VERIFICATION_AI_OVERWRITE.md`.

### TASK-002 — Establish versioned schema authority

**Source-bug-ID / severity:** BUG-001 / P1. **Objective:** make fresh and recovered DBs satisfy runtime SQL. **Current state/root cause:** incomplete bootstrap, no migrations/version. **Scope:** idempotent schema/migrations, version check, upgrade tests. **Out of scope:** undefined historical data transformation. **Files to inspect:** `db.py`, backups, docs, tests. **Likely files to change:** `db.py`, migration/schema files, tests/docs. **Expected behavior:** empty and supported backup DBs upgrade correctly. **Acceptance criteria:** all tables/columns/indexes and first writes verify. **Regression test:** isolated empty/backup upgrade matrix. **Risk:** high migration/data risk. **Dependencies:** none; prerequisite for TASK-006/008. **Evidence:** `11_VERIFICATION_SCHEMA.md`.

### TASK-003 — Align AI provider policy

**Source-bug-ID / severity:** BUG-003 / P1. **Objective:** accepted provider setting must have a real scoring path. **Current state/root cause:** Gemini default/validation, Groq-only scorer. **Scope:** provider behavior, defaults, docs, fail-closed path, tests. **Out of scope:** adding Gemini unless product selects it. **Files to inspect:** `config.py`, `main.py`, `scorer.py`, docs, requirements. **Likely files to change:** same plus tests. **Expected behavior:** unsupported provider stops before DB writes. **Acceptance criteria:** provider matrix passes; fallback is not persisted as a normal score. **Regression test:** mocked provider matrix. **Risk:** high workflow/data-quality risk. **Dependencies:** provider decision. **Evidence:** `13_VERIFICATION_AI_PROVIDER.md`.

### TASK-004 — Remove broad daily Git staging

**Source-bug-ID / severity:** BUG-004 / P1. **Objective:** daily work must not commit unrelated files. **Current state/root cause:** `git add -A` is repository-wide. **Scope:** remove auto-commit or use strict artifact allow-list/ignores. **Out of scope:** rewriting history. **Files to inspect:** `run_daily.sh`, `.gitignore`, docs. **Likely files to change:** script, ignore rules, tests/docs. **Expected behavior:** only approved paths can be staged. **Acceptance criteria:** dirty-repo simulation keeps unrelated files out of index. **Regression test:** disposable Git repo test. **Risk:** high source-control risk. **Dependencies:** TASK-007 generated-artifact policy. **Evidence:** `14_VERIFICATION_GIT_AUTOMATION.md`.

### TASK-005 — Reproducible dependencies

**Source-bug-ID / severity:** BUG-005 / P1. **Objective:** documented install supports every daily module. **Current state/root cause:** `openpyxl` absent from requirements. **Scope:** runtime/test/optional declarations and smoke test. **Out of scope:** PiTail dependencies. **Files to inspect:** `requirements.txt`, daily modules, README/setup. **Likely files to change:** manifest/lock/docs/test setup. **Expected behavior:** clean install imports daily stages. **Acceptance criteria:** isolated install/import passes. **Regression test:** fresh virtual-environment smoke test. **Risk:** high deploy risk. **Dependencies:** TASK-003 may remove Gemini dependency. **Evidence:** `15_VERIFICATION_DEPENDENCIES.md`, `22_SAFE_TEST_RESULTS.md`.

### TASK-006 — Enforce relational/state integrity

**Source-bug-ID / severity:** BUG-006 / P2. **Objective:** reject orphan/invalid/duplicate state writes. **Current state/root cause:** foreign keys disabled; constraints incomplete. **Scope:** connection factory and safe constraints migration. **Out of scope:** full status model redesign. **Files to inspect:** `db.py`, schema/migrations, callers/tests. **Likely files to change:** DB layer, migrations, tests. **Expected behavior:** invalid parent/state/pair writes fail. **Acceptance criteria:** every app connection enables FKs; constraints tested. **Regression test:** isolated invalid-write suite. **Risk:** medium/high migration risk. **Dependencies:** TASK-002. **Evidence:** `16_VERIFICATION_FOREIGN_KEYS.md`.

### TASK-007 — Atomic/recoverable daily outputs

**Source-bug-ID / severity:** BUG-007 / P2. **Objective:** define consistent state after stage failure. **Current state/root cause:** sequential direct DB/artifact writes, no staging/recovery. **Scope:** atomic output publishing, run manifest, recovery policy. **Out of scope:** distributed external-API transaction. **Files to inspect:** script, generators, backup procedure, docs. **Likely files to change:** daily script/generators/tests/docs. **Expected behavior:** prior complete outputs remain or run is explicitly recoverable. **Acceptance criteria:** stage-failure scenarios meet documented invariant. **Regression test:** temporary-workspace fault injection. **Risk:** medium. **Dependencies:** TASK-004/009. **Evidence:** `17_VERIFICATION_ATOMICITY.md`.

### TASK-008 — Truthful atomic CV persistence

**Source-bug-ID / severity:** BUG-008 / P2. **Objective:** never report CV saved when storage failed. **Current state/root cause:** INSERT Boolean ignored, timestamp ID collision, no transaction. **Scope:** return contract, ID, transaction, tests. **Out of scope:** CV quality/content redesign. **Files to inspect:** `cv_factory.py`, `content_library.py`, `db.py`. **Likely files to change:** same plus tests/migration if needed. **Expected behavior:** failure has explicit result and no usage increment. **Acceptance criteria:** collision/error atomicity verified. **Regression test:** forced DB collision/error. **Risk:** medium. **Dependencies:** TASK-002/006. **Evidence:** `18_VERIFICATION_CV_PERSISTENCE.md`.

### TASK-009 — Centralize runtime paths

**Source-bug-ID / severity:** BUG-009 / P2. **Objective:** CWD-independent canonical inputs/outputs. **Current state/root cause:** mixed absolute and relative paths. **Scope:** shared project-root path policy/tests. **Out of scope:** general packaging redesign. **Files to inspect:** config, DB, main, export/report/dashboard, shell script. **Likely files to change:** `config.py`, listed modules, script, docs/tests. **Expected behavior:** no accidental DB/log/report path. **Acceptance criteria:** alternate-CWD matrix passes. **Regression test:** temporary-CWD suite. **Risk:** medium. **Dependencies:** TASK-007. **Evidence:** `19_VERIFICATION_PATHS.md`.

### TASK-010 — Safe report URL rendering

**Source-bug-ID / severity:** BUG-010 / P2. **Objective:** render only safe source links. **Current state/root cause:** unvalidated stored URL in raw HTML href. **Scope:** URL parsing/allow-list/attribute encoding. **Out of scope:** source reputation scoring. **Files to inspect:** `fetchers.py`, `db.py`, HTML generator, tests. **Likely files to change:** URL utility/generator/tests. **Expected behavior:** only safe absolute http(s) URLs render. **Acceptance criteria:** hostile values are rejected or inert. **Regression test:** quote/markup/non-http URL fixture. **Risk:** medium security. **Dependencies:** none. **Evidence:** `20_VERIFICATION_HTML_URLS.md`.

