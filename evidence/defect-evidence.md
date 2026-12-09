# Defect Evidence

## Defect 1 — Patient age upper boundary was not enforced

### Requirement
Patient age must be within the permitted range of 0 to 120, inclusive. Invalid values must be rejected.

### Reproduction on the original starter

- Test: `test_extraction_rejects_patient_age_above_catalog_maximum`
- Test file: `/tmp/theragenx-minicase-baseline/tests/test_baseline_age_validation.py`
- Input: `patient_age = 121`
- Expected: HTTP 422 with validation errors.
- Observed: HTTP 201. The original application accepted and persisted the invalid age.

**Baseline command:**
```bash
cd /tmp/theragenx-minicase-baseline
MINICASE_BASE_URL=http://127.0.0.1:8766 \
python -m pytest tests/test_baseline_age_validation.py -v
```

**Baseline result:**
```text
FAILED
Expected HTTP 422, but received HTTP 201
patient_age: 121
case_id: MC-0003
1 failed
```

### Impact
An invalid patient age could be accepted and persisted, resulting in incorrect patient demographic data.

### Root cause
The creation-from-extraction path did not apply case validation before inserting the record. The upper-bound comparison also treated the configured maximum incorrectly.

### Fix
- Applied case validation before inserting an extracted case.
- Corrected the maximum-boundary comparison so age 120 is valid and age 121 is rejected.

### Regression verification

The corresponding regression test in the fixed project is:

`test_reviewer_cannot_create_case_with_invalid_patient_age`

**Fixed-version command:**
```bash
pytest tests/api/test_case_creation.py::test_reviewer_cannot_create_case_with_invalid_patient_age -v
```

**Fixed-version result:**
```text
PASSED
1 passed, 2 warnings
```

Additional boundary verification:
- `patient_age = 121`: HTTP 422.
- `patient_age = 120`: HTTP 201.
- Valid `patient_age = 42`: HTTP 201.

### Evidence location
- Regression test: `tests/api/test_case_creation.py`
- Fix: `app/minicase/cases.py`
- Fix: `app/minicase/validation.py`
- Fix commit: `cd5f146`

---

## Defect 2 — Patient age was not persisted with event changes

### Requirement
A reviewer must be able to update scalar fields and add or delete events in the same save operation. The saved changes must survive reload.

### Reproduction
- Test: `tests/ui/test_reviewer_workflow.py`
- Operation: change patient_age and modify the event list in one save.
- Expected: both the scalar update and event changes persist.
- Observed on original implementation: the event-update SQL branch did not update patient_age, so the previous age remained stored.

### Impact
The UI could report a successful save while the patient's age remained unchanged in persistent storage.

### Root cause
The SQL update branch used when events were added or deleted omitted the patient_age column and its corresponding parameter.

### Fix
Included patient_age in the SQL update statement and parameter list for the event-update branch.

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
- Fix commit: `47046d7`

---

## Verification notes

- Defect 1 has an automated before-and-after reproduction: the baseline test failed because the original application returned HTTP 201, while the fixed implementation's corresponding regression test passed with HTTP 422.
- The baseline and fixed-version tests have different names and implementations but exercise the same invalid-age requirement.
- Defect 2's original-starter observation was recorded during reproduction; the documented browser regression verifies the corrected behaviour.
- The supplied extractor implementation `app/minicase/extractor.py` was not modified.
