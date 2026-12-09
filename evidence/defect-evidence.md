# Defect Evidence

## Defect 1 — Patient age upper boundary was not enforced

### Requirement
Patient age must be within the permitted range of 0 to 120, inclusive.
Invalid values must be rejected.

### Reproduction on the original starter
- Test: `test_reviewer_cannot_create_case_with_invalid_patient_age`
- Input: patient_age = 121
- Expected: HTTP 422 with validation errors.
- Observed on original starter: HTTP 201; the invalid case was accepted.

### Impact
An invalid patient age could be accepted and persisted, resulting in
incorrect patient demographic data.

### Root cause
The creation-from-extraction path did not apply the case validation
before inserting the record. The upper-bound comparison also treated
the configured maximum incorrectly.

### Fix
- Applied case validation before inserting an extracted case.
- Corrected the maximum-boundary comparison so age 120 is valid
  and age 121 is rejected.

### Regression verification
- patient_age = 121: HTTP 422.
- patient_age = 120: HTTP 201.
- Valid patient_age = 42: HTTP 201.
- API regression suite passed.

### Evidence location
- Test: `tests/api/test_case_creation.py`
- Fix: `app/minicase/cases.py`
- Fix: `app/minicase/validation.py`
- Commit: `cd5f146`

---

## Defect 2 — Patient age was not persisted with event changes

### Requirement
A reviewer must be able to update scalar fields and add or delete events
in the same save operation. The saved changes must survive reload.

### Reproduction
- Test: `tests/ui/test_reviewer_workflow.py`
- Operation: change patient_age and modify the event list in one save.
- Expected: both the scalar update and event changes persist.
- Observed on original implementation: the event-update SQL branch did
  not update patient_age, so the previous age remained stored.

### Impact
The UI could report a successful save while the patient's age remained
unchanged in persistent storage.

### Root cause
The SQL update branch used when events were added or deleted omitted
the patient_age column and its corresponding parameter.

### Fix
Included patient_age in the SQL update statement and parameter list
for the event-update branch.

### Regression verification
- Updated patient_age to 55 while changing events.
- Independently read the case through the API.
- Confirmed patient_age = 55.
- Confirmed the untouched sibling event remained.
- Confirmed the deleted event was absent.
- Confirmed the newly added event was present.
- Reloaded the browser page and reopened the case.
- Confirmed patient_age = 55 after reload.

### Evidence location
- Test: `tests/ui/test_reviewer_workflow.py`
- Fix: `app/minicase/cases.py`
- Commit: `47046d7`

---

## Verification note

The regression tests verify the corrected behaviour. The original-starter
observations above were recorded during manual reproduction before the fixes.
The supplied extractor implementation was not modified.
