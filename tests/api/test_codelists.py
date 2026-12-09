def test_reviewer_can_read_reporter_types(reviewer_client):
    response = reviewer_client.get("/codelists/reporter_types")

    # Verify HTTP response
    assert response.status_code == 200
    assert "application/json" in response.headers["content-type"]

    # Verify response structure and values
    reporter_types = response.json()

    assert isinstance(reporter_types, list)
    assert len(reporter_types) == 5

    assert reporter_types == [
        {"id": 1, "label": "Physician"},
        {"id": 2, "label": "Pharmacist"},
        {"id": 3, "label": "Other Health Professional"},
        {"id": 4, "label": "Lawyer"},
        {"id": 5, "label": "Consumer"},
    ]