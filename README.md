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

The latest local execution completed successfully, including all automated checks and the three-run extractor evaluation.

### Run the Automated Test Suite Separately

Start the application on port 8000 in another terminal, then execute:

```bash
python -m pytest tests/api tests/ui tests/evaluation -v \
  --junitxml=evidence/pytest-results.xml
```

Latest verified regression result:

**15 passed, 0 failed.**

### Run Extractor Evaluation Separately

With the application running on port 8000:

```bash
python -m tests.evaluation.evaluate_extractor
```

This evaluates all ten reports across three runs, for 30 real API calls.

Do not confuse the scoring unit tests with the extractor evaluation. Scoring tests use controlled input data; the three-run evaluation calls the actual extractor endpoint.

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
- The same assertion passed against the fixed application, which returned HTTP 422.

### Defect 2 — Combined Scalar and Event Updates

The original event-update SQL branch did not persist `patient_age` when a scalar change was submitted together with event additions or deletions.

Fix:

- Added `patient_age` to the SQL update statement and parameters.
- Verified the combined update through the API, SQLite and browser reload.

Detailed reproduction and regression evidence:

`evidence/defect-evidence.md`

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
| 2 | 82 | 3 | 1 | 0 | 1 | 95.35% |
| 3 | 83 | 3 | 0 | 0 | 1 | 96.51% |

### Aggregate Results

- Correct: 248
- Wrong: 9
- Missing: 1
- Extra: 0
- Paired absent: 3
- Scored denominator: 258
- Aggregate score: **96.12%**
- Observed run range: **95.35%–96.51%**
- Total API calls: 30

The pooled score excludes paired-absent comparisons.

### Per-Field Results

| Field | Correct | Wrong | Missing | Denominator | Score |
|---|---:|---:|---:|---:|---:|
| receipt_date | 30 | 0 | 0 | 30 | 100.00% |
| reporter_type | 30 | 0 | 0 | 30 | 100.00% |
| patient_age | 24 | 3 | 0 | 27 | 88.89% |
| term | 57 | 0 | 0 | 57 | 100.00% |
| serious | 56 | 0 | 1 | 57 | 98.25% |
| onset_date | 51 | 6 | 0 | 57 | 89.47% |

### High-Confidence Wrong Predictions

Three recurring High-confidence errors were identified:
