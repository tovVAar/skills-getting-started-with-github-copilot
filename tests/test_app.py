from fastapi.testclient import TestClient

from src.app import app

client = TestClient(app)


def test_signup_adds_participant_and_updates_activity_state():
    activity_name = "Chess Club"
    email = "newstudent@mergington.edu"

    # ensure the student is not already registered
    client.delete(f"/activities/{activity_name}/unregister?email={email}")

    response = client.post(f"/activities/{activity_name}/signup?email={email}")
    assert response.status_code == 200, response.text

    activities = client.get("/activities").json()
    assert email in activities[activity_name]["participants"]

    cleanup = client.delete(f"/activities/{activity_name}/unregister?email={email}")
    assert cleanup.status_code == 200, cleanup.text


def test_duplicate_signup_is_rejected():
    activity_name = "Programming Class"
    email = "duplicate@mergington.edu"

    client.delete(f"/activities/{activity_name}/unregister?email={email}")

    first = client.post(f"/activities/{activity_name}/signup?email={email}")
    second = client.post(f"/activities/{activity_name}/signup?email={email}")

    assert first.status_code == 200, first.text
    assert second.status_code == 400, second.text

    client.delete(f"/activities/{activity_name}/unregister?email={email}")
