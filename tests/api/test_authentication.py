
def test_codelist_rejects_request_without_token(unauthenticated_client):

    response = unauthenticated_client.get(
        "/codelists/reporter_types"
    )

    assert response.status_code == 401
    assert "application/json" in response.headers["content-type"]

    response_body = response.json()

    assert "errors" in response_body
    assert isinstance(response_body["errors"], list)
    assert response_body["errors"][0]["field"] is None
    assert response_body["errors"][0]["message"] == "Missing or invalid token"
