from tests.support.openapi_validator import validate_openapi_schema
def test_reviewer_can_create_case_from_extraction(reviewer_client):

    payload = {
        "extraction": {
            "fields": {
                "receipt_date": {
                    "value": "2026-01-15",
                    "confidence": "High"
                },
                "reporter_type": {
                    "value": 1,
                    "label": "Physician",
                    "confidence": "High"
                },
                "patient_age": {
                    "value": 42,
                    "confidence": "High"
                },
                "events": [
                    {
                        "term": {
                            "value": "Headache",
                            "confidence": "High"
                        },
                        "serious": {
                            "value": False,
                            "confidence": "High"
                        },
                        "onset_date": {
                            "value": "2026-01-10",
                            "confidence": "High"
                        }
                    }
                ]
            }
        }
    }

    response = reviewer_client.post("/cases", payload)
    
    

    # Verify HTTP response
    assert response.status_code == 201
    assert "application/json" in response.headers["content-type"]
    validate_openapi_schema(response.json(), "Case")

    # Verify created case
    case = response.json()

    assert case["case_id"].startswith("MC-")
    assert case["receipt_date"] == "2026-01-15"
    assert case["reporter_type"] == 1
    assert case["patient_age"] == 42

    # Verify event
    assert len(case["events"]) == 1
    assert case["events"][0]["term"] == "Headache"
    assert case["events"][0]["serious"] is False

def test_reviewer_cannot_create_case_with_invalid_patient_age(reviewer_client):

    payload = {
        "extraction": {
            "fields": {
                "receipt_date": {
                    "value": "2026-01-15",
                    "confidence": "High"
                },
                "reporter_type": {
                    "value": 1,
                    "label": "Physician",
                    "confidence": "High"
                },
                "patient_age": {
                    "value": 121,
                    "confidence": "High"
                },
                "events": []
            }
        }
    }

    response = reviewer_client.post("/cases", payload)

    assert response.status_code == 422
    assert "application/json" in response.headers["content-type"]
    validate_openapi_schema(response.json(), "Errors")

    response_body = response.json()

    assert "errors" in response_body
    assert isinstance(response_body["errors"], list)
    assert len(response_body["errors"]) > 0

def test_reviewer_can_create_case_with_maximum_patient_age(reviewer_client):

    payload = {
        "extraction": {
            "fields": {
                "receipt_date": {
                    "value": "2026-01-15",
                    "confidence": "High"
                },
                "reporter_type": {
                    "value": 1,
                    "label": "Physician",
                    "confidence": "High"
                },
                "patient_age": {
                    "value": 120,
                    "confidence": "High"
                },
                "events": []
            }
        }
    }

    response = reviewer_client.post("/cases", payload)

    assert response.status_code == 201
    assert response.json()["patient_age"] == 120

def test_rejected_edit_preserves_previously_saved_case(reviewer_client):
    # Create an independent valid case.
    payload = {
        "extraction": {
            "fields": {
                "receipt_date": {
                    "value": "2026-02-15",
                    "confidence": "High"
                },
                "reporter_type": {
                    "value": 1,
                    "label": "Physician",
                    "confidence": "High"
                },
                "patient_age": {
                    "value": 45,
                    "confidence": "High"
                },
                "events": []
            }
        }
    }

    create_response = reviewer_client.post("/cases", payload)

    assert create_response.status_code == 201
    assert "application/json" in create_response.headers["content-type"]


    created_case = create_response.json()
    case_id = created_case["case_id"]

    original_age = created_case["patient_age"]
    assert original_age == 45

    # Attempt an invalid edit.
    patch_response = reviewer_client.patch(
        f"/cases/{case_id}",
        {"patient_age": 121}
    )

    assert patch_response.status_code == 422
    assert "application/json" in patch_response.headers["content-type"]
    validate_openapi_schema(patch_response.json(), "Errors")

    error_body = patch_response.json()
    assert "errors" in error_body
    assert isinstance(error_body["errors"], list)
    assert len(error_body["errors"]) > 0

    # Independently read the case after the rejected edit.
    read_response = reviewer_client.get(f"/cases/{case_id}")

    assert read_response.status_code == 200
    assert "application/json" in read_response.headers["content-type"]
    validate_openapi_schema(read_response.json(), "Case")

    saved_case = read_response.json()

    # The rejected edit must not change previously saved data.
    assert saved_case["case_id"] == case_id
    assert saved_case["patient_age"] == original_age
