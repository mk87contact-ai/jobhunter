# Target 6 — SQLite Foreign Keys

**Verdict: CONFIRMED** — High confidence.

Read-only inspection returned `PRAGMA foreign_keys = 0`. `db.py` opens independent connections and contains no `PRAGMA foreign_keys=ON`. The schema defines relationships from risk/application/task/CV/calendar records to their parents.

The live snapshot has zero detected orphans and `foreign_key_check` reports none. That demonstrates current cleanliness, not enforcement: the present connection policy permits future orphan writes. The schema also lacks status `CHECK` constraints and a uniqueness rule for application `(job_id, profile_id)`.

**Affected files:** `db.py`, `jobs.db`.

**Root cause / impact:** declared relationships are not enabled or fully enforced; future invalid relationship/state writes can persist.

**Recommended fix:** centralize connections with foreign keys enabled and migrate appropriate unique/check constraints.

**Regression test:** isolated invalid-FK/status/duplicate-pair writes must fail.

