# Extractor Evaluation Findings

## Method
- Evaluated all 10 supplied reports.
- Executed 3 independent runs per report.
- Total: 30 calls to the real /extract API endpoint.
- Used the isolated runner and temporary SQLite database.
- Events matched one-to-one using normalized terms.
- Case and whitespace normalized; punctuation preserved.
- False, zero, null and paired-absent values retained.
- Extractor implementation treated as fixed.

## Latest Reproducibility Results

| Run | Correct | Wrong | Missing | Extra | Paired absent | Score |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 82 | 3 | 1 | 0 | 1 | 95.35% |
| 2 | 81 | 3 | 2 | 0 | 1 | 94.19% |
| 3 | 82 | 3 | 1 | 0 | 1 | 95.35% |

Aggregate:
- Correct: 245
- Wrong: 9
- Missing: 4
- Extra: 0
- Paired absent: 3
- Scored denominator: 258
- Aggregate score: 94.96%
- Observed run range: 94.19%–95.35%

## High-confidence wrong predictions

| Report | Field | Expected | Predicted | Confidence |
|---|---|---|---|---|
| doc-05 | Hepatic enzyme increased onset_date | 2026-02-03 | 2026-03-02 | High |
| doc-08 | Muscle pain onset_date | 2026-06-05 | 2026-05-06 | High |
| doc-09 | patient_age | 0 | 8 | High |

These three errors recurred in all three runs.

## Missing values

| Report | Field | Expected | Predicted | Confidence | Runs |
|---|---|---|---|---|---|
| doc-03 | Shortness of breath serious | true | null | Low | 1, 2 and 3 |
| doc-07 | Fall with hip fracture serious | true | null | Low | 2 |

Reporter type was correct but marked Low confidence in doc-03 and doc-07.

## Paired-absent behavior

doc-04 has patient_age null in both expected and extracted data. These values were counted separately as paired absent and excluded from the score denominator.

## Confidence threshold and trade-off

Low-confidence predictions should be routed for human review. This flags the missing seriousness values and low-confidence reporter-type predictions.

A High-confidence-only policy is insufficient: doc-05, doc-08 and doc-09 contain incorrect High-confidence predictions. Confidence must not be treated as a guarantee of correctness.

## Evidence

- run-1-summary.json
- run-2-summary.json
- run-3-summary.json
- overall-summary.json
- run-1/, run-2/ and run-3/ per-report JSON files
