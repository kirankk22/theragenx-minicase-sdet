
# MiniCase — SDET Automation Assessment

## Project Overview

MiniCase is a local web application for reviewing fictional drug-safety reports.

This assessment covers:

- API automation and validation.
- Browser-based reviewer workflows.
- Defect reproduction and regression testing.
- Extractor evaluation against supplied reference data.
- SQLite persistence verification.
- Continuous integration using GitHub Actions.

The supplied extractor implementation and original report/reference files were treated as fixed and were not modified.

## Technology Stack

- Python 3.12
- FastAPI and Uvicorn
- SQLite
- Pytest
- Playwright for Python
- Requests
- JSON Schema and OpenAPI schema validation
- Git and GitHub Actions

## Repository Structure

| Path | Description |
|---|---|
| `app/` | FastAPI application and supplied extractor |
| `web/` | Browser-based reviewer interface |
| `documents/` | Ten supplied synthetic safety reports |
| `expected/` | Reference extraction values |
| `tests/api/` | API, validation and authorization tests |
| `tests/ui/` | Reviewer browser workflow tests |
| `tests/evaluation/` | Extractor scoring and evaluation scripts |
| `tests/support/` | Shared test support |
| `evidence/` | Test reports, defect evidence, risk map and extractor results |
| `scripts/run_checks.sh` | Isolated one-command test and evaluation runner |
| `.github/workflows/ci.yml` | GitHub Actions workflow |

## Environment Setup

Python 3.12 is the verified version.

```bash
python3.12 -m venv .venv
source .venv/bin/activate

python -m pip install --upgrade pip
python -m pip install -r app/requirements.txt
python -m pip install pytest pytest-playwright requests pyyaml jsonschema openapi-schema-validator

python -m playwright install chromium
```

## Run the Application Manually

```bash
python -m uvicorn minicase.main:app --app-dir app --host 127.0.0.1 --port 8000
```

Open:

- Reviewer application: http://127.0.0.1:8000/
- Health endpoint: http://127.0.0.1:8000/health
- API documentation: http://127.0.0.1:8000/docs

The default SQLite database is `data/minicase.db`.

To use another database, set `MINICASE_DB` to its path before starting the application.

### Demo Roles

| Role | Sandbox token | Access |
|---|---|---|
| Reviewer | `reviewer-token-7f3a` | Read and write |
| Reader | `reader-token-2c9d` | Read only |

Authenticated API operations use:

`Authorization: Bearer <token>`

`GET /health` does not require authentication.

## Automated Testing

### One-Command Execution

After installing the dependencies and Chromium, run:

```bash
./scripts/run_checks.sh
```

The script:

1. Creates an isolated temporary SQLite database.
2. Starts the application on port 8765.
3. Waits for the health endpoint.
4. Runs API, browser and evaluation tests.
5. Executes the extractor evaluation against the real `/extract` endpoint.
6. Saves test and evaluation evidence.
7. Stops the service and removes the temporary database.

The existing default database is not used by this runner.

### Run the Automated Test Suite Separately

Start the application on port 8000 in another terminal, then execute:

```bash
python -m pytest tests/api tests/ui tests/evaluation -v \
  --junitxml=evidence/pytest-results.xml
```

Latest saved JUnit result:

**15 passed, 0 failed, 0 skipped.**

See [`evidence/pytest-results.xml`](evidence/pytest-results.xml).

### Run Extractor Evaluation Separately

With the application running on port 8000:

```bash
python -m tests.evaluation.evaluate_extractor
```

This evaluates all ten reports across three runs, for 30 real API calls.

Scoring unit tests use controlled input data. The three-run evaluation calls the actual extractor endpoint.

## Automated Test Coverage

The suite covers:

- API health and authentication.
- Codelists and authorization roles.
- Case creation and validation boundaries.
- Rejected updates and preservation of previous values.
- Browser-based reviewer workflows.
- Extractor scoring and event matching.
- Missing, wrong, extra and paired-absent values.
- High-confidence incorrect predictions.
- Strict comparison of Boolean and numeric values.

The evaluation scoring tests include five focused tests covering value comparison, event matching, missing/wrong/extra predictions, High-confidence errors and Boolean-versus-numeric comparison.

### Browser Workflow

The browser workflow covers:

- Creating a case from a supplied report through the UI.
- Editing a scalar field.
- Adding and deleting events.
- Saving and reopening the case.
- Verifying persisted values through an independent API read.
- Verifying that an untouched sibling event survives.
- Identifying events using stored record IDs.

SQLite persistence was also inspected using a read-only connection and compared with the API response.

## Defects Reproduced and Fixed

### Defect 1 — Patient Age Validation

The original extraction-based creation path accepted patient age 121 with HTTP 201 instead of rejecting it with HTTP 422.

Fix:

- Applied case validation before insertion.
- Corrected the inclusive upper-bound comparison.
- Verified age 120 is accepted and age 121 rejected.

Baseline evidence:

- Untouched starter commit: `f281af2`.
- Automated baseline regression assertion failed because the API returned HTTP 201.
- The corresponding assertion passed against the fixed application, which returned HTTP 422.

### Defect 2 — Combined Scalar and Event Updates

The original event-update SQL branch did not persist `patient_age` when a scalar change was submitted together with event additions or deletions.

Fix:

- Added `patient_age` to the SQL update statement and parameters.
- Verified the combined update through the API and browser reload.

Detailed reproduction and regression evidence:

[`evidence/defect-evidence.md`](evidence/defect-evidence.md)

## Extractor Evaluation Results

### Evaluation Method

- Ten supplied reports.
- Three independent runs.
- Thirty calls to the real `/extract` endpoint.
- Field-level comparison against expected JSON.
- One-to-one event matching using normalized terms.
- Punctuation preserved during event matching.
- False, zero, null and paired-absent values handled separately.
- High-confidence wrong and extra predictions identified.
- Extractor implementation left unchanged.

### Run Results

| Run | Correct | Wrong | Missing | Extra | Paired absent | Score |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 83 | 3 | 0 | 0 | 1 | 96.51% |
| 2 | 81 | 3 | 2 | 0 | 1 | 94.19% |
| 3 | 81 | 3 | 2 | 0 | 1 | 94.19% |

### Aggregate Results

- Correct: 245
- Wrong: 9
- Missing: 4
- Extra: 0
- Paired absent: 3
- Scored denominator: 258
- Pooled score: **94.96%**
- Observed run range: **94.19%–96.51%**
- Total API calls: 30

The pooled score excludes paired-absent comparisons.

### Per-Field Results

| Field | Correct | Wrong | Missing | Extra | Paired absent | Denominator | Score |
|---|---:|---:|---:|---:|---:|---:|---:|
| receipt_date | 30 | 0 | 0 | 0 | 0 | 30 | 100.00% |
| reporter_type | 30 | 0 | 0 | 0 | 0 | 30 | 100.00% |
| patient_age | 24 | 3 | 0 | 0 | 3 | 27 | 88.89% |
| term | 57 | 0 | 0 | 0 | 0 | 57 | 100.00% |
| serious | 53 | 0 | 4 | 0 | 0 | 57 | 92.98% |
| onset_date | 51 | 6 | 0 | 0 | 0 | 57 | 89.47% |

### High-Confidence Wrong Predictions

Three recurring High-confidence errors were identified:

| Report | Field | Expected | Predicted | Confidence |
|---|---|---|---|---|
| doc-05 | Hepatic enzyme increased — onset date | 2026-02-03 | 2026-03-02 | High |
| doc-08 | Muscle pain — onset date | 2026-06-05 | 2026-05-06 | High |
| doc-09 | Patient age | 0 | 8 | High |

The onset-date errors demonstrate that a High confidence label does not guarantee correctness. The patient-age error also shows why zero must be treated as a valid value rather than as missing data.

Four missing seriousness values were observed in the latest three-run evaluation. The per-report evaluation JSON contains the detailed evidence.

### Evaluation Threshold and Interpretation

The configured release threshold was 94%.

The pooled score of 94.96% exceeded this threshold. However, the repeated High-confidence errors are material findings and should not be hidden by the aggregate score.

A High-confidence-only review policy would not catch these observed errors. A production workflow should include appropriate validation and human review for consequential extracted values.

### Evaluation Evidence

- [Overall evaluation summary](evidence/extractor/overall-summary.json)
- [Evaluation status](evidence/extractor/evaluation-status.json)
- [Run 1 summary](evidence/extractor/run-1-summary.json)
- [Run 2 summary](evidence/extractor/run-2-summary.json)
- [Run 3 summary](evidence/extractor/run-3-summary.json)
- [Detailed evaluation findings](evidence/extractor/evaluation-findings.md)

Per-report JSON evidence is available under:

- `evidence/extractor/run-1/`
- `evidence/extractor/run-2/`
- `evidence/extractor/run-3/`

## Risk Map and Regression Coverage

The four highest-priority observed risks and their corresponding regression tests are documented in:

[`evidence/risk-map.md`](evidence/risk-map.md)

The risks cover:

1. High-confidence incorrect event onset dates.
2. Incorrect extraction of patient age zero.
3. Missing seriousness values.
4. Scalar and event changes not persisting together.

The saved JUnit report records 15 passed tests and zero failures or skips. The risk map connects the identified risks to the relevant automated assertions and records remaining gaps.

## SQLite Persistence Verification

A read-only SQLite inspection was performed against the fixed application's database.

The stored case ID and patient age were compared with a fresh API response. The inspected record was `MC-0001`, with patient age `55`.

Detailed evidence: [`evidence/sqlite-persistence-evidence.md`](evidence/sqlite-persistence-evidence.md)

The browser workflow also verifies persistence through a fresh API read and page reload.

## Assumptions and Limitations

- The supplied `openapi.yaml` is treated as the API contract.
- The supplied `catalog.json` is treated as the source of valid catalog values.
- The original report documents, expected JSON files and extractor implementation are treated as fixed assessment inputs.
- Event comparison uses normalized event terms for one-to-one matching, irrespective of event order.
- Punctuation is preserved during event matching.
- Paired-absent values are excluded from the scored denominator and reported separately.
- The evaluation covers the ten supplied reports and three runs; it is not a claim of production-scale extractor accuracy.
- The configured 94% threshold is an assessment evaluation threshold, not a validated clinical safety threshold.
- The automated suite uses an isolated temporary SQLite database. The read-only database inspection is a separate manual verification.

## CI and Reproducibility

The GitHub Actions workflow is configured to run on pushes and pull requests.

It installs the Python dependencies and Playwright Chromium, then executes:

```bash
./scripts/run_checks.sh
```

The workflow uploads test and evaluation evidence, including JUnit results, extractor summaries, runner logs, risk map and defect evidence.

Repository:

https://github.com/kirankk22/theragenx-minicase-sdet

A successful CI run is available here:

[GitHub Actions run](https://github.com/kirankk22/theragenx-minicase-sdet/actions/runs/48264291687)

## Original Starter Integrity

The original starter ZIP was inventoried and compared with the working project.

The following supplied assessment inputs were verified unchanged:

- `app/minicase/extractor.py`
- `catalog.json`
- `openapi.yaml`
- All ten files under `documents/`
- All ten files under `expected/`

Other application and browser files were compared against the starter. The intentional application changes are limited to the case-creation validation and scalar/event update behaviour. Additional dependency and ignore-file changes support schema validation and local development hygiene.

## AI Assistance Disclosure

AI assistance was used during parts of implementation, test development, debugging and documentation.

The application changes, test executions, baseline defect reproduction, extractor API evaluations and evidence were independently checked against the supplied assessment materials and local execution results.

## Reviewer Handoff

- Repository: https://github.com/kirankk22/theragenx-minicase-sdet
- Branch: `test-framework-setup`
- Original submitted SHA: `713c640924fb3024181cc4827b6da9528ea64128`
- Untouched starter baseline: `f281af2`
- CI evidence: [GitHub Actions run](https://github.com/kirankk22/theragenx-minicase-sdet/actions/runs/48264291687)

The final post-audit commit SHA should be recorded here after the remaining audit changes are committed and pushed.

Reviewer access to the private repository should be confirmed before handoff. If repository access cannot be provided, use the requested ZIP fallback.

### Remaining handoff details

Before final submission, record:

- Actual active assessment time.
- Final pushed commit SHA.
- Confirmed reviewer invitation/access.
- Final CI run URL and result.
- Any remaining known limitations.
