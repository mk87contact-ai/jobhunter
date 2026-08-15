# Target 8 — CV Persistence

**Verdict: CONFIRMED** — High confidence.

`cv_factory.generate_cv()` constructs a second-resolution unique `cv_id`, calls `db.execute_query()` for the insert, ignores its Boolean result, increments content usage, then returns the CV dictionary. `execute_query()` returns `False` on SQL failure. The live `cv_versions.cv_id` is unique, so rapid calls can collide.

**Affected files:** `cv_factory.py`, `content_library.py`, `db.py`, `jobs.db`.

**Root cause / impact:** no checked persistence result and no transaction around CV insert plus usage increments; callers can see false success and inaccurate usage.

**Recommended fix:** collision-resistant IDs, structured failure result, and single transaction.

**Regression test:** force collision/error and assert no success return or usage increment.

