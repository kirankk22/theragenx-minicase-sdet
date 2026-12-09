# MiniCase — SDET Automation Assessment

## Project overview

MiniCase is a local web application for reviewing fictional drug-safety reports. This assessment adds API automation, browser workflow automation, defect reproduction and regression coverage, extractor evaluation, persistence verification, and continuous integration.

The supplied extractor implementation and original report/reference files were treated as fixed.

## Technology stack

- Python 3.12
- FastAPI and Uvicorn
- SQLite
- Pytest
- Playwright (Python)
- Requests
- Git and GitHub Actions

## Repository structure

| Path | Description |
|---|---|
| `app/` | FastAPI application and supplied extractor |
| `web/` | Browser-based reviewer interface |
| `documents/` | Ten supplied synthetic safety reports |
| `expected/` | Reference extraction values |
| `tests/api/` | API, validation and authorization tests |
| `tests/ui/` | Reviewer browser workflow test |
| `tests/evaluation/` | Extractor scoring and evaluation scripts |
| `tests/support/` | Shared test support |
| `evidence/` | Test reports, defect evidence, risk map and extractor results |
| `scripts/run_checks.sh` | Isolated one-command test and evaluation runner |
| `.github/workflows/ci.yml` | GitHub Actions workflow |

## Environment setup

Python 3.12 is the verified version.

```bash
python3.12 -m venv .venv
source .venv/bin/activate

python -m pip install --upgrade pip
python -m pip install -r app/requirements.txt
python -m pip install pytest pytest-playwright requests pyyaml

python -m playwright install chromium
```

## Run the application manually

```bash
python -m uvicorn minicase.main:app --app-dir app --host 127.0.0.1 --port 8000
```

Open:

- Reviewer application: http://127.0.0.1:8000/
- Health endpoint: http://127.0.0.1:8000/health
- API documentation: http://127.0.0.1:8000/docs

The default SQLite database is `data/minicase.db`.

To use another database, set `MINICASE_DB` to its path before starting the application.

### Demo roles

| Role | Sandbox token | Access |
|---|---|---|
| Reviewer | `reviewer-token-7f3a` | Read and write |
| Reader | `reader-token-2c9d` | Read only |

Authenticated API operations use:

`Authorization: Bearer <token>`

`GET /health` does not require authentication.

## Automated testing

### One-command execution

After installing the dependencies and Chromium, run:

```bash
./scripts/run_checks.sh
```

The script:

1. Creates an isolated temporary SQLite database.
2. Starts the application on port 8765.
3. Waits for the health endpoint.
4. Runs API, browser and evaluation unit tests.
5. Executes the extractor evaluation against the real `/extract` endpoint.
6. Saves test and evaluation evidence.
7. Stops the service and removes the temporary database.

The existing default database is not used by this runner.

### Run the automated test suite separately

Start the application on port 8000 in another terminal, then execute:

```bash
python -m pytest tests/api tests/ui tests/evaluation -v \
  --junitxml=evidence/pytest-results.xml
```

### Run extractor evaluation separately

With the application running on port 8000:

```bash
python -m tests.evaluation.evaluate_extractor
```

This evaluates all ten reports across three runs, for 30 real API calls.

## Automated test coverage

The verified local test suite contains:

| Area | Tests |
|---|---:|
| API authentication, health, codelists, roles and case creation | 8 |
| Browser reviewer workflow | 1 |
| Extractor scoring | 3 |
| **Total** | **12** |

Latest verified local result: **12 passed**.

The browser workflow covers:
- Creating a case from a supplied report through the UI.
- Editing a scalar field.
- Adding and deleting events.
- Saving and reopening the case.
- Verifying persisted values through an independent API read.
- Verifying that an untouched sibling event survives.
- Identifying events using stored record IDs.

SQLite persistence was also inspected using a read-only connection and compared with the API response.

## Defects reproduced and fixed

### Defect 1 — Patient age validation

The original extraction-based creation path accepted patient age 121 with HTTP 201 instead of rejecting it with HTTP 422.

Fix:
- Applied case validation before insertion.
- Corrected the inclusive upper-bound comparison.
- Verified age 120 is accepted and age 121 rejected.

### Defect 2 — Combined scalar and event updates

The original event-update SQL branch did not persist `patient_age` when a scalar change was submitted together with event additions or deletions.

Fix:
- Added `patient_age` to the SQL update statement and parameters.
- Verified the combined update through the API, SQLite and browser reload.

Detailed reproduction and regression evidence:

`evidence/defect-evidence.md`

## Extractor evaluation results

Evaluation method:
- Ten supplied reports.
- Three independent runs.
- Thirty calls to the real `/extract` endpoint.
- Field-level comparison against expected JSON.
- One-to-one event matching using normalized terms.
- Punctuation preserved during event matching.
- False, zero, null and paired-absent values handled separately.

### Latest reproducibility results

| Run | Correct | Wrong | Missing | Extra | Score |
|---|---:|---:|---:|---:|---:|
| 1 | 82 | 3 | 1 | 0 | 95.35% |
| 2 | 81 | 3 | 2 | 0 | 94.19% |
| 3 | 82 | 3 | 1 | 0 | 95.35% |

Aggregate:
- Correct: 245
- Wrong: 9
- Missing: 4
- Extra: 0
- Paired absent: 3
- Scored denominator: 258
- Aggregate score: **94.96%**
- Observed run range: **94.19%–95.35%**

Three recurring High-confidence errors were identified:
- doc-05: incorrect event onset date.
- doc-08: incorrect event onset date.
- doc-09: patient age zero extracted as eight.

Low-confidence missing seriousness values were also identified. These findings support human review rather than treating confidence as a guarantee of correctness.

The supplied extractor was not modified.

Detailed evidence:
- `evidence/extractor/evaluation-findings.md`
- `evidence/extractor/overall-summary.json`
- `evidence/extractor/run-1-summary.json`
- `evidence/extractor/run-2-summary.json`
- `evidence/extractor/run-3-summary.json`
- `evidence/extractor/run-1/`, `run-2/`, `run-3/`

## Risk map

The four highest identified risks and their test references, observed results, impacts and follow-up assertions are documented in:

`evidence/risk-map.md`

## Continuous integration

GitHub Actions workflow:

`.github/workflows/ci.yml`

The workflow runs on pushes and pull requests. It:
- Sets up Python 3.12.
- Installs application and test dependencies.
- Installs Playwright Chromium.
- Runs `scripts/run_checks.sh`.
- Uploads test and extractor evidence, including on failure.

Latest verified GitHub Actions run:
- Workflow: MiniCase SDET CI
- Branch: `test-framework-setup`
- Commit: `0378e98`
- Result: Successful

Workflow runs:
https://github.com/kirankk22/theragenx-minicase-sdet/actions

## Git history

| Commit | Description |
|---|---|
| `f281af2` | Untouched starter baseline |
| `cd5f146` | API coverage and extraction validation fix |
| `47046d7` | Browser workflow and combined update fix |
| `0378e98` | Automation, extractor evaluation and CI evidence |

Repository:

https://github.com/kirankk22/theragenx-minicase-sdet

The repository is private. Reviewer access must be granted to the account specified in the assessment invitation.

## AI assistance and independent verification

AI assistance was used for planning, test design, implementation guidance, code drafting, debugging and documentation.

The candidate independently executed the commands, reviewed the changes, reproduced and verified the application behaviour, ran the automated tests, inspected SQLite in read-only mode, reviewed the evaluation evidence and verified the GitHub Actions result.

## Active work time

Recorded active work time at the latest checkpoint: **3 hours 30 minutes**.

## Remaining limitations and next checks

- The extractor has recurring incorrect High-confidence predictions. Its implementation was intentionally left unchanged.
- Low-confidence and missing seriousness predictions require human review.
- Confirm reviewer access using the account details in the assignment invitation.
- Perform a final repository and submission review before sharing the final commit and CI links.
