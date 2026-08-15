# Phase 3 — Targeted Verification Summary

| FINDING-ID | Verdict | Confidence | Affected files | Evidence, root cause, impact | Recommended fix | Regression test |
|---|---|---|---|---|---|---|
| BUG-001 | CONFIRMED | High | `db.py`, DB, backups | Bootstrap omits runtime schema; no migration authority; fresh/recovery failure. | Versioned idempotent migrations. | Empty/backup upgrade matrix. |
| BUG-002 | CONFIRMED | High | fetchers/main/db | Raw update full-upserts and erases analysis. | Separate refresh/reanalysis contracts. | Changed-offer preservation test. |
| BUG-003 | CONFIRMED | High | config/main/scorer/docs | Gemini accepted but Groq-only scorer persists valid fallback. | Align/fail closed. | Provider matrix. |
| BUG-004 | CONFIRMED | High | daily script/gitignore | `git add -A` stages all unignored dirt. | Remove/allow-list Git staging. | Dirty-repo test. |
| BUG-005 | CONFIRMED | High | requirements/export/daily | Mandatory `openpyxl` undeclared. | Complete/pin dependencies. | Clean install import smoke. |
| BUG-006 | CONFIRMED | High | db/schema | FK enforcement off; constraints incomplete; current data clean. | Enable FKs/add constraints. | Invalid relationship tests. |
| BUG-007 | CONFIRMED | High | daily/generators | Direct sequential writes, no snapshot/backup/recovery. | Stage/atomic output and run manifest. | Failure injection. |
| BUG-008 | CONFIRMED | High | CV/db/content | Failed CV insert ignored; usage still changes. | Check result + transaction. | Forced collision/error. |
| BUG-009 | CONFIRMED | High | DB/report/export/main | Mixed CWD and absolute paths. | Shared root paths. | Alternate-CWD suite. |
| BUG-010 | CONFIRMED | High | fetch/db/html | Stored unvalidated URL rendered in raw href. | http(s) validation + escaping. | Hostile URL fixture. |

No P1/P2 finding was downgraded, not reproduced, or a false positive. All targeted verification was source inspection and read-only database metadata analysis.

