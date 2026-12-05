from copy import deepcopy

import pytest
from fastapi.testclient import TestClient

from src.app import activities, app


@pytest.fixture
def client():
	original_activities = deepcopy(activities)
	with TestClient(app) as test_client:
		yield test_client
	activities.clear()
	activities.update(original_activities)


def test_list_activities(client):
	# Arrange

	# Act
	response = client.get("/activities")

	# Assert
	assert response.status_code == 200
	assert response.json() == activities


def test_signup_success(client):
	# Arrange
	activity_name = next(iter(activities))
	email = "new.participant@example.com"

	# Act
	response = client.post(
		f"/activities/{activity_name}/signup", params={"email": email}
	)

	# Assert
	assert response.status_code == 200
	assert email in activities[activity_name]["participants"]


def test_duplicate_signup_returns_400(client):
	# Arrange
	activity_name = next(iter(activities))
	email = "duplicate.participant@example.com"
	client.post(f"/activities/{activity_name}/signup", params={"email": email})

	# Act
	response = client.post(
		f"/activities/{activity_name}/signup", params={"email": email}
	)

	# Assert
	assert response.status_code == 400


def test_unregister_success(client):
	# Arrange
	activity_name = next(iter(activities))
	email = "leaving.participant@example.com"
	client.post(f"/activities/{activity_name}/signup", params={"email": email})

	# Act
	response = client.delete(
		f"/activities/{activity_name}/signup", params={"email": email}
	)

	# Assert
	assert response.status_code == 200
	assert email not in activities[activity_name]["participants"]


def test_unregister_missing_participant_returns_404(client):
	# Arrange
	activity_name = next(iter(activities))
	email = "not.signed.up@example.com"

	# Act
	response = client.delete(
		f"/activities/{activity_name}/signup", params={"email": email}
	)

	# Assert
	assert response.status_code == 404


def test_signup_unknown_activity_returns_404(client):
	# Arrange
	activity_name = "Unknown Activity"

	# Act
	response = client.post(
		f"/activities/{activity_name}/signup",
		params={"email": "participant@example.com"},
	)

	# Assert
	assert response.status_code == 404
