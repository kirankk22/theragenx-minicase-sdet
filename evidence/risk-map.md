
# MiniCase Risk Map

The following are the four highest risks identified through API tests,
browser workflow tests, scoring tests and the 30-call extractor evaluation.

## Risk 1 — Incorrect event onset dates with High confidence

- Requirement: Extracted event values must be compared field by field against expected report data. High-confidence incorrect predictions must be identified and reported.
- Test ID: `test_missing_wrong_extra_and_high_confidence_issue`
- Test level: Evaluation / scoring test, supported by real API extractor evaluation.
- Evidence: `evidence/extractor/run-1-summary.json`, `run-2-summary.json`, `run-3-summary.json`.
- Risk level: High.
- Observed result: doc-05 and doc-08 produced incorrect onset dates with High confidence in all three runs.
- Impact: Incorrect dates could be accepted as reliable clinical information.
- Automated assertion coverage: Included in the 15 assertion statements in `tests/evaluation/test_scoring.py`. This is a file-level count, not a risk-specific count.
- Result: Scoring tests passed; the real extractor evaluation exposed the repeated errors.
- Gap / next assertion: Add a release policy that blocks or requires review when a High-confidence prediction differs from expected data. The current pooled accuracy gate alone does not prevent these errors.

## Risk 2 — Patient age zero incorrectly extracted

- Requirement: Preserve valid zero values and compare extracted values without treating zero as missing.
- Test ID: `test_false_zero_null_and_correct_values`
- Test level: Evaluation / scoring test, supported by real API extractor evaluation.
- Evidence: `evidence/extractor/run-1-summary.json`, `run-2-summary.json`, `run-3-summary.json`.
- Risk level: High.
- Observed result: doc-09 expected patient_age 0 but the extractor returned 8 with High confidence in all three runs.
- Impact: Incorrect patient demographic information may be stored or used during review.
- Automated assertion coverage: Included in the 15 assertion statements in `tests/evaluation/test_scoring.py`. This is a file-level count, not a risk-specific count.
- Result: Scoring tests passed; the evaluator correctly counted the observed mismatch.
- Gap / next assertion: Add a dedicated regression case for an extracted patient age of zero and flag the observed High-confidence mismatch.

## Risk 3 — Event seriousness missing

- Requirement: Extracted event fields must preserve expected Boolean values, including true and false, and missing values must be counted.
- Test ID: `test_missing_wrong_extra_and_high_confidence_issue`
- Test level: Evaluation / scoring test, supported by real API extractor evaluation.
- Evidence: `evidence/extractor/run-1-summary.json`, `run-2-summary.json`, `run-3-summary.json`.
- Risk level: High.
- Observed result: doc-03 returned null instead of true for Shortness of breath seriousness in all three runs. doc-07 returned null instead of true in runs 2 and 3. Both predictions had Low confidence.
- Impact: Serious events may be represented without their seriousness flag.
- Automated assertion coverage: Included in the 15 assertion statements in `tests/evaluation/test_scoring.py`. This is a file-level count, not a risk-specific count.
- Result: Scoring tests passed; the evaluation recorded five missing seriousness values.
- Gap / next assertion: Add explicit regression cases for expected serious=true values and route missing or Low-confidence seriousness predictions for human review.

## Risk 4 — Combined scalar and event update persistence

- Requirement: A reviewer must be able to edit scalar fields and add or delete events in one save operation. Changes must survive reload and remain consistent with an independent API read.
- Test ID: `test_reviewer_can_create_edit_delete_and_reload_case`
- Test level: Browser UI / end-to-end integration test, with API persistence verification.
- Evidence: `tests/ui/test_reviewer_workflow.py` and `evidence/defect-evidence.md`.
- Risk level: High.
- Observed result: The original implementation did not persist patient_age when scalar changes were submitted together with event changes. The defect was fixed and the workflow verified with an API read and browser reload.
- Automated assertion coverage: 12 assertion statements in `tests/ui/test_reviewer_workflow.py`. This is a file-level count, not a risk-specific count.
- Result: Browser workflow regression test passed.
- Gap / next assertion: Keep the combined scalar/event update and reload workflow as a required regression test.

## Automated Test Coverage Summary

The full regression command was:

`python -m pytest tests/api tests/ui tests/evaluation -v`

Observed result: **13 passed, 0 failed**.

| Test level | Test files | Assert statements in source | Test result |
|---|---:|---:|---|
| API | 5 | 50 | Passed |
| Browser UI | 1 | 12 | Passed |
| Evaluation / scoring | 1 | 15 | Passed |
| Total | 7 | 77 | 13 test functions passed |

Assertion counts are source-level counts obtained by searching for Python `assert` statements. They are not presented as an exact count of individually executed assertions.

## Coverage and Remaining Gaps

- API and browser tests verify creation, validation, authorization, editing, event changes and persistence.
- OpenAPI response schemas are validated against the supplied specification.
- SQLite was inspected in read-only mode and compared with a fresh API read.
- Extractor evaluation executed 30 real API calls across 10 reports and three runs.
- The largest remaining quality gap is the extractor's incorrect High-confidence predictions.
- Patient age, seriousness and onset-date fields warrant additional targeted regression coverage.
- The extractor implementation is treated as fixed for this assignment. The evaluation records its observed behavior rather than silently changing its output.

## Next Check to Add First

Add a regression assertion that rejects or flags any High-confidence extracted value that differs from the expected value, beginning with the observed onset-date mismatches and patient-age mismatch.
