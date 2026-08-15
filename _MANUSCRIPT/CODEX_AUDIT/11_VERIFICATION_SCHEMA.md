# Target 1 — Database Schema Drift

**Verdict: CONFIRMED** — High confidence.

- `db.py:init_db()` is the only executable bootstrap definition located; no migration files/tables, schema version, lockfile, or container schema source exists.
- Live `jobs.db` has ten tables. Bootstrap creates only `jobs` and `risk_factors`, omitting Career OS/application/task tables and live `risk_factors.risk_engine_version` / `risk_scored_at`.
- `PRAGMA user_version=0`. Old backups contain only `jobs,risk_factors`; the phase-1 backup has Career OS tables but still lacks `applications,tasks`.

**Authoritative schema source:** none. `init_db()` is the executable candidate but is not authoritative for the live database.

**Fresh-install/recovery impact:** an empty DB or inspected old backup cannot satisfy current writer SQL without undocumented manual steps.

**Affected files:** `db.py`, `jobs.db`, `jobs_backup_before_*.db`.

**Root cause:** out-of-band schema evolution without versioned, idempotent migration ownership.

**Recommended fix:** introduce one versioned bootstrap/migration mechanism and supported backup upgrade paths.

**Regression test:** upgrade empty and supported backup snapshots in isolated DBs; assert all runtime tables/columns and writes.

