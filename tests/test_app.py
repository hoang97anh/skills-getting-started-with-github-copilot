import copy

from fastapi.testclient import TestClient
import pytest

from src.app import app, activities

client = TestClient(app)


@pytest.fixture(autouse=True)
def reset_activities():
    """Reset the in-memory activities dict before and after each test."""
    original = copy.deepcopy(activities)
    try:
        yield
    finally:
        activities.clear()
        activities.update(original)


def test_get_activities():
    resp = client.get("/activities")
    assert resp.status_code == 200
    data = resp.json()
    assert isinstance(data, dict)
    # basic expected key
    assert "Chess Club" in data


def test_signup_and_unregister_flow():
    email = "test_user@example.com"
    activity = "Chess Club"

    # ensure clean state
    assert email not in activities[activity]["participants"]

    # signup
    r = client.post(f"/activities/{activity}/signup?email={email}")
    assert r.status_code == 200
    json = r.json()
    assert "Signed up" in json.get("message", "")
    assert email in activities[activity]["participants"]

    # duplicate signup should return 400
    r2 = client.post(f"/activities/{activity}/signup?email={email}")
    assert r2.status_code == 400

    # unregister
    r3 = client.delete(f"/activities/{activity}/unregister?email={email}")
    assert r3.status_code == 200
    assert email not in activities[activity]["participants"]

    # unregistering again returns 404
    r4 = client.delete(f"/activities/{activity}/unregister?email={email}")
    assert r4.status_code == 404


def test_signup_nonexistent_activity():
    r = client.post("/activities/ThisDoesNotExist/signup?email=x@x.com")
    assert r.status_code == 404


def test_unregister_nonexistent_activity():
    r = client.delete("/activities/Nope/unregister?email=x@x.com")
    assert r.status_code == 404
