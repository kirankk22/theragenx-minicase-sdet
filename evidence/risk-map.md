# MiniCase Risk Map

The following are the four highest risks identified through API tests, browser workflow tests, scoring tests and the 30-call extractor evaluation.

## Risk 1 — Incorrect event onset dates with High confidence

- Requirement: Extracted event values must be compared field by field against expected report data. High-confidence incorrect predictions must be identified and reported.
- Test ID: `test_high_confidence_wrong_event_date_and_missing_seriousness`
- Test level: Evaluation / scoring test, supported by real API extractor evaluation.
- Evidence: `evidence/extractor/run-1-summary.json`, `run-2-summary.json`, `run-3-summary.json`.
- Risk level: High.
- Observed result: doc-05 and doc-08 produced incorrect onset dates with High confidence in all three runs.
- Impact: Incorrect dates could be accepted as reliable clinical information.
- Automated assertion coverage: The scoring test verifies that incorrect High-confidence event dates are identified.
- Regression result: The scoring test passed. The real extractor evaluation exposed the repeated prediction errors.
- Remaining gap: The current pooled accuracy gate does not independently block every High-confidence incorrect prediction.
- Next assertion: Add a release-policy test that requires review or blocks release when a High-confidence prediction differs from its expected value.

## Risk 2 — Patient age zero incorrectly extracted

- Requirement: Preserve valid zero values and compare extracted values without treating zero as missing.
- Test ID: `test_false_zero_null_and_correct_values`
- Test level: Evaluation / scoring test, supported by real API extractor evaluation.
- Evidence: `evidence/extractor/run-1-summary.json`, `run-2-summary.json`, `run-3-summary.json`.
- Risk level: High.
- Observed result: doc-09 expected patient_age 0 but the extractor returned 8 with High confidence in all three runs.
- Impact: Incorrect patient demographic information may be stored or used during review.
- Automated assertion coverage: The scoring test covers false, zero, null and correct-value comparisons.
- Regression result: The scoring test passed. The real extractor evaluation correctly counted the observed mismatch.
- Remaining gap: The observed doc-09 mismatch needs an explicit release-policy assertion.
- Next assertion: Add a targeted regression fixture for expected age zero versus predicted age eight with High confidence.

## Risk 3 — Event seriousness missing

- Requirement: Extracted event fields must preserve expected Boolean values, including true and false, and missing values must be counted.
- Test ID: `test_high_confidence_wrong_event_date_and_missing_seriousness`
- Test level: Evaluation / scoring test, supported by real API extractor evaluation.
- Evidence: `evidence/extractor/run-1-summary.json`, `run-2-summary.json`, `run-3-summary.json`, and per-report JSON evidence.
- Risk level: High.
- Observed result: The latest three-run evaluation recorded four missing `serious` predictions across 57 scored comparisons. All four occurred in the `serious` field.
- Impact: Serious events may be represented without their seriousness flag.
- Automated assertion coverage: The scoring test covers missing event-field values and their scoring treatment.
- Regression result: The scoring test passed. The real evaluation recorded four missing seriousness values.
- Remaining gap: Missing seriousness values need a clear review policy.
- Next assertion: Add a policy test requiring human review when an expected serious event has a missing seriousness prediction.

## Risk 4 — Combined scalar and event update persistence

- Requirement: A reviewer must be able to edit scalar fields and add or delete events in one save operation. Changes must survive reload and remain consistent with an independent API read.
- Test ID: `test_reviewer_can_create_edit_delete_and_reload_case`
- Test level: Browser UI / end-to-end integration test, with API persistence verification.
- Evidence: `tests/ui/test_reviewer_workflow.py` and `evidence/defect-evidence.md`.
- Risk level: High.
- Observed result: The original implementation did not persist patient_age when scalar changes were submitted together with event changes. The defect was fixed.
- Automated assertion coverage: The browser test verifies the updated scalar value, event deletion, event addition, independent API response and browser reload.
- Regression result: Browser workflow regression test passed.
- Additional persistence evidence: A separate read-only SQLite query confirmed that the database stored patient_age 55 for case MC-0001, matching the API response.
- Remaining gap: Keep the combined scalar/event update and reload workflow as a required regression test.
- Next assertion: Retain the independent database/API comparison in the automated persistence suite.

## Automated Test Coverage Summary

The full regression command was:

`python -m pytest tests/api tests/ui tests/evaluation -v`

Observed result: **15 passed, 0 failed**.

| Test level | Test files | Test result |
|---|---:|---|
| API | 5 | Passed |
| Browser UI | 1 | Passed |
| Evaluation / scoring | 1 | Passed |
| Total | 7 | 15 test functions passed |

### Risk coverage and pass status

- Highest risks identified: 4.
- Risks linked to automated test assertions: 4 of 4.
- Distinct regression test functions linked to these risks: 3.
- Corresponding regression test functions passed: 3 of 3.
- Browser persistence workflow: passed.
- Evaluation scoring tests: 5 passed.
- Real extractor evaluation: completed across 30 API calls, 10 reports and three runs.

**Important distinction:** Passing the scoring tests means the scoring logic correctly identifies the supplied wrong, missing and High-confidence values. It does not mean the real extractor is free of those errors. The extractor findings remain actual observed quality risks.

## Latest Extractor Evaluation Findings

The latest completed evaluation recorded:

| Run | Correct | Wrong | Missing | Extra | Paired absent | Score |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 83 | 3 | 0 | 0 | 1 | 96.51% |
| 2 | 81 | 3 | 2 | 0 | 1 | 94.19% |
| 3 | 81 | 3 | 2 | 0 | 1 | 94.19% |

Aggregate results:

- Correct: 245.
- Wrong: 9.
- Missing: 4.
- Extra: 0.
- Paired absent: 3.
- Scored denominator: 258.
- Pooled overall score: **94.96%**.
- Observed range: **94.19%–96.51%**.
- Total API calls: 30.
- Proposed release threshold: 94%.
- Release gate: Passed.

The pooled score excludes paired-absent comparisons.

The four missing predictions were all in the `serious` field. Three recurring High-confidence errors were observed: doc-05 onset date, doc-08 onset date and doc-09 patient age. Each recurred in all three runs.

The release gate passing does not eliminate the High-confidence prediction risks described above or mean that all fields are equally reliable.

The evaluation status manifest confirms:
- Status: completed.
- Reports completed: 30/30.
- Runs completed: 3/3.
- Release gate: passed.
- Error: null.

## Defect Reproduction and Fix Evidence

The patient-age extraction validation defect was reproduced against the untouched starter:

- Baseline commit: `f281af2`.
- Input: patient_age 121.
- Expected response: HTTP 422.
- Actual response: HTTP 201.
- Actual returned patient_age: 121.
- Automated baseline regression test: 1 failed, as expected.

The same regression test was run against the fixed implementation:

- Fixed implementation under test: submitted commit `713c640`.
- Expected response: HTTP 422.
- Actual response: HTTP 422.
- Automated regression test: 1 passed.

This provides before-and-after automated evidence for the age-validation fix.

## Coverage and Remaining Gaps

- API and browser tests verify creation, validation, authorization, editing, event changes and persistence.
- OpenAPI response schemas are validated against the supplied specification.
- SQLite was independently inspected in read-only mode and compared with the API response.
- Extractor evaluation executed 30 real API calls across 10 reports and three runs.
- The largest remaining quality gap is the extractor's incorrect High-confidence predictions.
- Patient age, seriousness and onset-date fields warrant additional targeted release-policy assertions.
- The extractor implementation is treated as fixed for this assessment. The evaluation records its observed behavior rather than silently changing its output.

## Next Checks to Add

1. Add a release-policy assertion for High-confidence incorrect onset dates.
2. Add a targeted assertion for the doc-09 patient-age mismatch.
3. Add a review-policy assertion for missing seriousness values.
4. Keep independent database/API persistence verification in the regression suite.
