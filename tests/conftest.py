import json
import os
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import pytest


@pytest.fixture(scope="session")
def base_url():
    return os.getenv("EVENTS_API_BASE_URL", "http://127.0.0.1:5000").rstrip("/")


@pytest.fixture
def api(base_url):
    def send(method, path, *, payload=None, token=None):
        headers = {}
        data = None
        if payload is not None:
            data = json.dumps(payload).encode("utf-8")
            headers["Content-Type"] = "application/json"
        if token is not None:
            headers["Authorization"] = f"Bearer {token}"

        request = Request(base_url + path, data=data, headers=headers, method=method)
        try:
            response = urlopen(request, timeout=5)
        except HTTPError as error:
            response = error

        with response:
            return response.status, json.load(response)

    return send