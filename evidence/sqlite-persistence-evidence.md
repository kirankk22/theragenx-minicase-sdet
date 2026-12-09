# SQLite Persistence Verification Evidence

## Objective

Verify that data persisted in SQLite matches a fresh authenticated API response.

## Database Details

- Database: `/tmp/theragenx-minicase-fixed.db`
- Access mode: Read-only (`mode=ro`)
- Table: `cases`
- Case ID: `MC-0001`

## SQLite Inspection

The database was opened using SQLite URI read-only mode.

Tables returned:
- cases
- events
- sqlite_sequence

Stored record:

| Field | SQLite value |
|---|---|
| case_id | MC-0001 |
| receipt_date | 2026-01-15 |
| reporter_type | 1 |
| patient_age | 55 |

## API Verification

Request: GET /cases/MC-0001

Authentication: Reviewer token.

Response:
- HTTP status: 200 OK
- Content-Type: application/json
- Case ID: MC-0001
- Receipt date: 2026-01-15
- Reporter type: 1
- Patient age: 55

## Comparison

| Field | SQLite | API | Result |
|---|---|---|---|
| case_id | MC-0001 | MC-0001 | Match |
| receipt_date | 2026-01-15 | 2026-01-15 | Match |
| reporter_type | 1 | 1 | Match |
| patient_age | 55 | 55 | Match |

**Result: PASS**

All four inspected fields matched.

## Execution Notes

- SQLite inspection used read-only mode.
- API request used reviewer authentication.
- Application ran on 127.0.0.1:8767.
- No database writes were performed during inspection.
- This was a manual verification, separate from automated pytest tests.

## Reproducibility

The database path is local to the assessment environment and is not included as a repository dependency.
