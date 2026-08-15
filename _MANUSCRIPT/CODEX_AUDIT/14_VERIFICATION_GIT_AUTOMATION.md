# Target 4 — Git Automation Blast Radius

**Verdict: CONFIRMED** — High confidence.

After all daily stages, `run_daily.sh` performs `git status --porcelain`, `git add -A`, and `git commit`. `git add -A` stages every tracked change and every unignored addition/deletion. It has no generated-artifact allow-list.

The daily flow can change the database, SQLite journals, logs, workbook, HTML, and JSON. Current worktree metadata shows untracked `_MANUSCRIPT/`, `docs/`, and SQLite WAL/SHM files; `.gitignore` does not exclude them. Tracked database modifications would also be staged.

**Affected files:** `run_daily.sh`, `.gitignore`, all unignored worktree paths.

**Root cause / impact:** repository-wide staging from scheduled automation can commit unrelated user work, audit documents, journals, and sensitive data.

**Recommended fix:** remove automatic commit or stage an explicit approved artifact list; ignore transient journals as appropriate.

**Regression test:** disposable dirty repository confirms unrelated paths never enter index/commit.

