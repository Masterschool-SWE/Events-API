from uuid import uuid4

import pytest


PUBLIC_EVENT = {
    "title": "Pytest-Meetup",
    "date": "2027-01-15T18:00:00",
    "is_public": True,
    "requires_admin": False,
}


@pytest.fixture
def credentials():
    return {"username": f"pytest_{uuid4().hex}", "password": "Pytest-Passwort-123"}


@pytest.fixture
def registration(api, credentials):
    return api("POST", "/api/auth/register", payload=credentials)


@pytest.fixture
def login(api, credentials, registration):
    status, body = registration
    assert status == 201, body
    return api("POST", "/api/auth/login", payload=credentials)


@pytest.fixture
def public_event(api, login):
    status, body = login
    assert status == 200, body
    return api("POST", "/api/events", payload=PUBLIC_EVENT, token=body["access_token"])


def test_health_endpoint_returns_healthy(api):
    status, body = api("GET", "/api/health")
    assert status == 200, body
    assert body["status"] == "healthy"


def test_register_user_creates_new_user(registration, credentials):
    status, body = registration
    assert status == 201, body
    assert body["user"]["username"] == credentials["username"]


def test_login_returns_jwt_token(login):
    status, body = login
    assert status == 200, body
    assert isinstance(body["access_token"], str)
    assert body["access_token"]


def test_create_public_event_succeeds_with_token(public_event):
    status, event = public_event
    assert status == 201, event
    for field, expected in PUBLIC_EVENT.items():
        assert event[field] == expected


def test_rsvp_to_public_event_succeeds_without_token(api, public_event):
    status, event = public_event
    assert status == 201, event

    status, rsvp = api("POST", f"/api/rsvps/event/{event['id']}", payload={"attending": True})
    assert status == 201, rsvp
    assert rsvp["event_id"] == event["id"]
    assert rsvp["attending"] is True
    assert rsvp["user_id"] is None


def test_register_rejects_duplicate_username(api, credentials, registration):
    status, body = registration
    assert status == 201, body

    status, body = api("POST", "/api/auth/register", payload=credentials)
    assert status == 400, body
    assert body["error"] == "Username already exists"


def test_create_event_without_token_returns_401(api):
    status, body = api("POST", "/api/events", payload=PUBLIC_EVENT)
    assert status == 401, body
    assert body["msg"] == "Missing Authorization Header"


def test_rsvp_to_protected_event_without_token_returns_401(api, login):
    status, body = login
    assert status == 200, body

    event_data = {
        **PUBLIC_EVENT,
        "title": "Geschütztes Pytest-Meetup",
        "is_public": False,
    }
    status, event = api(
        "POST", "/api/events", payload=event_data, token=body["access_token"]
    )
    assert status == 201, event
    assert event["is_public"] is False

    status, body = api(
        "POST", f"/api/rsvps/event/{event['id']}", payload={"attending": True}
    )
    assert status == 401, body
    assert body["error"] == "Authentication required for this event"