def test_reader_can_read_reporter_types(reader_client):
    response = reader_client.get("/codelists/reporter_types")

    assert response.status_code == 200
    assert "application/json" in response.headers["content-type"]

    reporter_types = response.json()

    assert isinstance(reporter_types, list)
    assert len(reporter_types) == 5

def test_reader_cannot_create_case(reader_client):
    payload = {
        "receipt_date": "2026-01-15",
        "reporter_type": 1,
        "patient_age": 42,
        "events": [
            {
                "term": "Headache",
                "serious": False,
                "onset_date": "2026-01-10"
            }
        ]
    }

    response = reader_client.post("/cases", payload)

    assert response.status_code == 403
    assert "application/json" in response.headers["content-type"]

    response_body = response.json()

    assert "errors" in response_body
    assert isinstance(response_body["errors"], list)