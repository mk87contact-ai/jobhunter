# Phase 2B — Database Integrity Audit

**Mode:** SQLite inspected exclusively with `sqlite3 -readonly`; aggregate/structural queries only. No records, schema, journal, or migration state were changed.

## Live database facts

- Asset: `jobs.db` (SQLite).
- Tables: `jobs`, `risk_factors`, `applications`, `tasks`, `content_library`, `master_career_profile`, `cv_versions`, `personal_brand_posts`, `publication_calendar`, `network_contacts`.
- Indexes: unique indexes for `jobs.url`, `content_id`, `cv_id`, `contact_id`, and `post_id`; non-unique indexes on `jobs.content_hash` and `jobs.normalized_url`.
- Foreign-key definitions exist, but `PRAGMA foreign_keys` returned **0**. `PRAGMA foreign_key_check` returned no present violations.
- `PRAGMA user_version` and `PRAGMA application_id` are both `0`; no migration/schema-history table exists.
- Aggregate integrity snapshot: 109 jobs, 109 risk rows, 1 application, 0 tasks, 1 CV version, 3 content records. No current orphan rows, duplicate URL/normalized URL/content-hash groups, invalid ATS/key-factor JSON, or invalid state values were found.
- Nearly all business columns are nullable; the current records happen not to have null classification, score, or created timestamp.

## Schema evolution evidence

The oldest inspected backup schemas contain only `jobs` and `risk_factors`. The live database has later Career OS tables; `jobs_backup_before_phase1.db` has the Career OS tables except `applications` and `tasks`. None of this evolution is represented by a migration file or by `db.py:init_db()`.

### FINDING-ID: BUG-001

| Field | Detail |
|---|---|
| Severity | P1 |
| Status | **CONFIRMED** |
| File / symbol | `db.py:init_db`; live `jobs.db` |
| Evidence | Bootstrap SQL omits seven live tables, `applications`, `tasks`, and two live `risk_factors` columns. The live DB contains all of them; backups demonstrate staged out-of-band evolution. |
| Root cause | Schema changes were made directly/out of band with no versioned migration authority. |
| Impact | Fresh deployments and recovery from old backups cannot reliably reach the schema expected by current application code. |
| Confidence | High |
| Verification method | Read-only schema and backup fingerprints; static bootstrap SQL comparison. |

### FINDING-ID: BUG-006

| Field | Detail |
|---|---|
| Severity | P2 |
| Status | **CONFIRMED** |
| File / symbol | `db.py` connection creation; live schema |
| Evidence | Every `sqlite3.connect()` call shown in `db.py` omits `PRAGMA foreign_keys=ON`; live `PRAGMA foreign_keys` returned 0. The schema defines FKs but has no unique constraint for `(applications.job_id, profile_id)` and no `CHECK` constraints for documented application/task status values. |
| Root cause | Referential and state integrity are modelled but not enabled/enforced at the connection/database level. |
| Impact | Current data is clean, but any write path can create orphaned records, duplicate application pairs, or unsupported states without database rejection. |
| Confidence | High |
| Verification method | Read-only pragma, schema inspection, and aggregate orphan/state/duplicate checks. |

## Direct-access observations

`db.py` is the main layer, but `report.py`, `export_to_excel.py`, `generate_dashboard_data.py`, and `generate_report_html.py` open SQLite directly. This duplicates DB path and connection policy. `export_to_excel.py` uses a relative database path, while `db.py` uses an absolute path (BUG-009).

## No current data corruption detected

The live snapshot did not reveal present foreign-key violations, duplicate natural keys, malformed serialized JSON, or invalid application/task state values. This does not mitigate the deployment/recovery drift in BUG-001 or the missing enforcement in BUG-006.

