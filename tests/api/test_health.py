
import requests


def test_health_endpoint_returns_ok(base_url):
    response = requests.get(f"{base_url}/health")

    assert response.status_code == 200
    assert "application/json" in response.headers["content-type"]
    assert response.json() == {"status": "ok"}
