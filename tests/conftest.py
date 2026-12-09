import os

import pytest

from tests.support.api_client import APIClient


@pytest.fixture(scope="session")
def base_url():
    return os.environ.get("MINICASE_BASE_URL", "http://127.0.0.1:8000")


@pytest.fixture
def reviewer_token():
    return "reviewer-token-7f3a"


@pytest.fixture
def reader_token():
    return "reader-token-2c9d"


@pytest.fixture
def reviewer_client(base_url, reviewer_token):
    return APIClient(base_url, reviewer_token)


@pytest.fixture
def reader_client(base_url, reader_token):
    return APIClient(base_url, reader_token)


@pytest.fixture
def unauthenticated_client(base_url):
    return APIClient(base_url)
