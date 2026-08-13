from copy import deepcopy

import pytest
from fastapi.testclient import TestClient

from src.app import activities, app


@pytest.fixture
def client():
    original_state = deepcopy(activities)

    with TestClient(app) as test_client:
        yield test_client

    activities.clear()
    activities.update(deepcopy(original_state))


def test_root_redirects_to_static_index(client):
    # Arrange
    # No setup required for the root route.

    # Act
    response = client.get("/", follow_redirects=False)

    # Assert
    assert response.status_code == 307
    assert response.headers["location"] == "/static/index.html"


def test_get_activities_returns_current_catalog(client):
    # Arrange
    # No setup required for reading the in-memory activity list.

    # Act
    response = client.get("/activities")

    # Assert
    assert response.status_code == 200
    payload = response.json()
    assert "Chess Club" in payload
    assert "participants" in payload["Chess Club"]
    assert isinstance(payload["Chess Club"]["participants"], list)


def test_signup_adds_participant_and_updates_activity_state(client):
    # Arrange
    activity_name = "Chess Club"
    email = "newstudent@mergington.edu"
    if email in activities[activity_name]["participants"]:
        client.delete(f"/activities/{activity_name}/unregister?email={email}")

    # Act
    response = client.post(f"/activities/{activity_name}/signup?email={email}")

    # Assert
    assert response.status_code == 200
    assert response.json()["message"] == f"Signed up {email} for {activity_name}"
    assert email in activities[activity_name]["participants"]

    cleanup = client.delete(f"/activities/{activity_name}/unregister?email={email}")
    assert cleanup.status_code == 200


def test_duplicate_signup_is_rejected(client):
    # Arrange
    activity_name = "Programming Class"
    email = "duplicate@mergington.edu"
    client.delete(f"/activities/{activity_name}/unregister?email={email}")

    # Act
    first_response = client.post(f"/activities/{activity_name}/signup?email={email}")
    second_response = client.post(f"/activities/{activity_name}/signup?email={email}")

    # Assert
    assert first_response.status_code == 200
    assert second_response.status_code == 400
    assert second_response.json()["detail"] == "Student already signed up for this activity"

    cleanup = client.delete(f"/activities/{activity_name}/unregister?email={email}")
    assert cleanup.status_code == 200


def test_signup_for_unknown_activity_returns_404(client):
    # Arrange
    activity_name = "Unknown Club"
    email = "student@mergington.edu"

    # Act
    response = client.post(f"/activities/{activity_name}/signup?email={email}")

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"


def test_unregister_removes_student_from_activity(client):
    # Arrange
    activity_name = "Basketball Team"
    email = "tempstudent@mergington.edu"
    client.delete(f"/activities/{activity_name}/unregister?email={email}")
    signup_response = client.post(f"/activities/{activity_name}/signup?email={email}")
    assert signup_response.status_code == 200

    # Act
    response = client.delete(f"/activities/{activity_name}/unregister?email={email}")

    # Assert
    assert response.status_code == 200
    assert response.json()["message"] == f"Unregistered {email} from {activity_name}"
    assert email not in activities[activity_name]["participants"]


def test_unregister_for_missing_student_returns_400(client):
    # Arrange
    activity_name = "Art Club"
    email = "notregistered@mergington.edu"
    client.delete(f"/activities/{activity_name}/unregister?email={email}")

    # Act
    response = client.delete(f"/activities/{activity_name}/unregister?email={email}")

    # Assert
    assert response.status_code == 400
    assert response.json()["detail"] == "Student not registered for this activity"
