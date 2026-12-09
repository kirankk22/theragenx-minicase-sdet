# MiniCase Risk Map

The following are the four highest risks identified from the automated tests
and the 30-call extractor evaluation.

## Risk 1 — Incorrect event onset dates with High confidence

- Requirement: Extracted event values must be compared field by field against
  the expected report data. High-confidence incorrect predictions must be
  identified and reported.
- Test reference: tests/evaluation/test_scoring.py;
  evidence/extractor/run-1-summary.json through run-3-summary.json.
- Risk level: High
- Observed result: doc-05 and doc-08 produced incorrect onset dates with
  High confidence in all three runs.
- Impact: Incorrect dates could be accepted as reliable clinical information.
- Gap / next assertion: Add a release gate that fails when a High-confidence
  prediction differs from the expected value.

## Risk 2 — Patient age zero incorrectly extracted

- Requirement: Preserve valid boundary values, including zero, and compare
  extracted values without treating zero as missing.
- Test reference: tests/evaluation/test_scoring.py;
  evidence/extractor/run-1-summary.json through run-3-summary.json.
- Risk level: High
- Observed result: doc-09 expected patient_age 0 but the extractor returned
  8 with High confidence in all three runs.
- Impact: Incorrect patient demographic information may be stored or used
  during review.
- Gap / next assertion: Add an explicit regression assertion for zero-valued
  patient age and flag this observed High-confidence mismatch.

## Risk 3 — Event seriousness missing

- Requirement: Extracted event fields must preserve expected boolean values,
  including true and false, and missing values must be counted.
- Test reference: tests/evaluation/test_scoring.py;
  evidence/extractor/run-1/, run-2/, and run-3/.
- Risk level: High
- Observed result: In the latest reproducibility evaluation, doc-03
  returned null instead of true for Shortness of breath seriousness in all
  three runs. doc-07 returned null instead of true for Fall with hip fracture
  seriousness in run 2. Both predictions had Low confidence.
- Impact: Serious events may be represented without their seriousness flag.
- Gap / next assertion: Add an explicit assertion for expected serious=true
  values and route Low-confidence or missing seriousness values for review.

## Risk 4 — Combined scalar and event update persistence

- Requirement: A reviewer must be able to edit scalar fields and add or delete
  events in one save operation. Changes must survive reload and remain
  consistent with an independent API read.
- Test reference: tests/ui/test_reviewer_workflow.py.
- Risk level: High
- Observed result: The original implementation did not persist patient_age
  when scalar changes were submitted together with event changes. The defect
  was fixed and the workflow verified with an API read and browser reload.
- Impact: Reviewers could believe a change was saved when the database
  retained the previous scalar value.
- Gap / next assertion: Keep the combined scalar/event update and reload
  workflow as a required regression test.

## Coverage and remaining gap

- API and browser tests verify creation, validation, authorization,
  editing, event changes, and persistence.
- SQLite was inspected in read-only mode and compared with a fresh API read.
- Extractor evaluation executed 30 real API calls across 10 reports.
- The largest remaining quality gap is the extractor's incorrect
  High-confidence predictions. The extractor is treated as fixed for this
  assignment; the evaluation evidence makes the risk visible rather than
  silently changing its behavior.
