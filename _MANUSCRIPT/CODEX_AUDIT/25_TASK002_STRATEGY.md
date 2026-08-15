# 25. TASK002 STRATEGY

## CURRENT SCHEMA SOURCE
The definitive source for database schema bootstrap is `db.py` in the `init_db()` function.

## CONFLICTS
There is a significant conflict between the schema in `db.py` and the actual `jobs.db`.
1. `db.py`'s `init_db()` only defines `jobs` and `risk_factors` tables.
2. The actual `jobs.db` contains additional tables created during implementation phases (`content_library`, `master_career_profile`, `cv_versions`, `personal_brand_posts`, `publication_calendar`, `network_contacts`, `applications`, `tasks`).
3. `db.py` does not contain the logic to create these tables, making the current `init_db()` insufficient for initializing a fresh database.

## TARGET SCHEMA AUTHORITY
`db.py` must become the authoritative source. The `init_db()` function must be updated to include ALL tables present in the production database to allow for deterministic bootstrap.

## MIGRATION STRATEGY
1. Update `db.py` to include `CREATE TABLE IF NOT EXISTS` statements for all tables currently existing in `jobs.db`.
2. Ensure that any future table additions are mirrored in `init_db()`.
3. Do not apply `ALTER TABLE` to existing production tables if they already match the desired state (idempotency).

## FILES TO CHANGE
- `db.py` (Update `init_db()`)

## TEST STRATEGY
- Create a temporary database and run `init_db()` to verify all tables are created correctly.
- Ensure existing functionality (e.g., `insert_job`, `insert_task`) is unaffected by the schema definition update.

## OPEN DECISIONS
- Confirmation required: Should I proactively update `db.py` to match the actual production schema in `init_db()`? (Recommended to ensure system bootstrapping capability).
EOF
