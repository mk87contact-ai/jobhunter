# CV_TAILORING_WORKFLOW_INTEGRATION_RESULT

## Changed Files
- application_workflow.py (added import and call to cv_tailoring.save_tailored_documents)
- tests/test_application_workflow.py (added test_update_application_sent_calls_tailoring)

## Tests Run
- tests/test_application_workflow.py
- Full regression (tests/)

## Results
- Integration tests passed.
- Full regression passed (60/60).

## Remaining Risks
- The integration assumes that `cv_versions` contains at least one record with a `profile_id` for the given `job_id`. If this table is empty, tailoring documents will not be generated for `APPLICATION_SENT`.
