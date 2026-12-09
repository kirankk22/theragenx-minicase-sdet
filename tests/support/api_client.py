
import requests


class APIClient:

    def __init__(self, base_url, token=None):
        self.base_url = base_url
        self.session = requests.Session()

        if token:
            self.session.headers.update({
                "Authorization": f"Bearer {token}"
            })

    def get(self, endpoint):
        return self.session.get(
            f"{self.base_url}{endpoint}"
        )

    def post(self, endpoint, payload=None):
        return self.session.post(
            f"{self.base_url}{endpoint}",
            json=payload
        )

    def patch(self, endpoint, payload=None):
        return self.session.patch(
            f"{self.base_url}{endpoint}",
            json=payload
        )
