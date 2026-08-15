# 10. CODEX TASK BACKLOG

## TASK-OS-001: Data Model Formalization
- **Title:** Formalize Domain Model in Code
- **Objective:** Introduce SQLAlchemy or dataclasses to define domain entities formally instead of dictionary-based handling.
- **Scope:** Convert existing dictionaries to objects, define relationships.
- **Files:** db.py, cv_factory.py, content_library.py.

## TASK-OS-002: Next Action Engine Enhancement
- **Title:** Expand Task Engine Logic
- **Objective:** Integrate more nuanced follow-up actions based on historical outcome analysis.
- **Scope:** Update `task_engine.py` logic.
- **Files:** task_engine.py, db.py.

## TASK-OS-003: Funnel Metrics Validation
- **Title:** Robust Pipeline Metrics
- **Objective:** Move funnel metrics calculation from placeholders to actual event tracking.
- **Scope:** Create `application_events` table and update tracking logic in `main.py`.
- **Files:** db.py, main.py.
