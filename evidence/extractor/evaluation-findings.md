
# Extractor Evaluation Findings

## Method

- Evaluated all 10 supplied reports.
- Executed 3 independent runs per report.
- Total: 30 calls to the real `/extract` API endpoint.
- Used the isolated runner and temporary SQLite database.
- Events matched one-to-one using normalized terms.
- Case and whitespace normalized; punctuation preserved.
- Strict type comparison used so that Boolean values are not treated as integers.
- False, zero, null and paired-absent values retained.
- Extractor implementation treated as fixed.

## Latest Reproducibility Results

| Run | Correct | Wrong | Missing | Extra | Paired absent | Score |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 82 | 3 | 1 | 0 | 1 | 95.35% |
| 2 | 81 | 3 | 2 | 0 | 1 | 94.19% |
| 3 | 81 | 3 | 2 | 0 | 1 | 94.19% |

### Aggregate Results

- Correct: 244
- Wrong: 9
- Missing: 5
- Extra: 0
- Paired absent: 3
- Scored denominator: 258
- Pooled score: **94.57%**
- Observed run range: **94.19%–95.35%**
- Total API calls: 30

The pooled score is calculated across all three runs, excluding paired-absent values.

## Per-field Evaluation

| Field | Correct | Wrong | Missing | Paired absent | Denominator | Score |
|---|---:|---:|---:|---:|---:|---:|
| receipt_date | 30 | 0 | 0 | 0 | 30 | 100.00% |
| reporter_type | 30 | 0 | 0 | 0 | 30 | 100.00% |
| patient_age | 24 | 3 | 0 | 3 | 27 | 88.89% |
| term | 57 | 0 | 0 | 0 | 57 | 100.00% |
| serious | 52 | 0 | 5 | 0 | 57 | 91.23% |
| onset_date | 51 | 6 | 0 | 0 | 57 | 89.47% |

## High-confidence Wrong Predictions

| Report | Field | Expected | Predicted | Confidence |
|---|---|---|---|---|
| doc-05 | Hepatic enzyme increased onset_date | 2026-02-03 | 2026-03-02 | High |
| doc-08 | Muscle pain onset_date | 2026-06-05 | 2026-05-06 | High |
| doc-09 | patient_age | 0 | 8 | High |

These three errors recurred in all three runs, producing nine high-confidence wrong predictions in aggregate.

This demonstrates that high confidence is not a guarantee of correctness.

## Missing Values

| Report | Field | Expected | Predicted | Confidence | Runs |
|---|---|---|---|---|---|
| doc-03 | Shortness of breath serious | true | null | Low | 1, 2 and 3 |
| doc-07 | Fall with hip fracture serious | true | null | Low | 2 and 3 |

The aggregate evaluation recorded five missing seriousness values.

Reporter type was correct but marked Low confidence in doc-03 and doc-07.

## Paired-absent Behavior

doc-04 has `patient_age` null in both expected and extracted data in each run.

These three paired-absent comparisons were counted separately and excluded from the scored denominator.

## Confidence Threshold and Trade-off

The proposed release threshold is **94% pooled accuracy** across the three runs.

- Observed pooled score: 94.57%.
- Release threshold: 94.00%.
- Release gate: PASSED.

Low-confidence predictions should be routed for human review. This includes the missing seriousness values and low-confidence reporter-type predictions.

A High-confidence-only policy is insufficient: doc-05, doc-08 and doc-09 contain incorrect High-confidence predictions.

The release gate passing does not mean all fields are equally reliable. Patient age and onset date remain weaker fields and warrant targeted validation and additional regression coverage.

## Evidence

- `run-1-summary.json`
- `run-2-summary.json`
- `run-3-summary.json`
- `overall-summary.json`
- Per-report JSON outputs under the three run directories.
- Scoring tests under `tests/evaluation/`.

The original extractor implementation was not modified.
