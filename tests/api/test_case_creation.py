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