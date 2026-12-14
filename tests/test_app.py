from src.app import activities


class TestRoot:
    def test_root_redirects_to_static_index(self, client):
        response = client.get("/", follow_redirects=False)
        assert response.status_code == 307
        assert response.headers["location"] == "/static/index.html"


class TestGetActivities:
    def test_returns_all_activities(self, client):
        response = client.get("/activities")
        assert response.status_code == 200
        data = response.json()
        assert data.keys() == activities.keys()

    def test_activity_has_expected_shape(self, client):
        data = client.get("/activities").json()
        chess = data["Chess Club"]
        assert set(chess) == {
            "description", "schedule", "max_participants", "participants"}
        assert isinstance(chess["max_participants"], int)
        assert isinstance(chess["participants"], list)


class TestSignup:
    def test_signup_adds_participant(self, client):
        response = client.post(
            "/activities/Chess Club/signup",
            params={"email": "newstudent@mergington.edu"})
        assert response.status_code == 200
        assert "newstudent@mergington.edu" in response.json()["message"]
        assert "newstudent@mergington.edu" in activities["Chess Club"]["participants"]

    def test_signup_unknown_activity_returns_404(self, client):
        response = client.post(
            "/activities/Nonexistent Club/signup",
            params={"email": "someone@mergington.edu"})
        assert response.status_code == 404
        assert response.json()["detail"] == "Activity not found"

    def test_duplicate_signup_returns_400(self, client):
        email = "michael@mergington.edu"
        assert email in activities["Chess Club"]["participants"]
        response = client.post(
            "/activities/Chess Club/signup", params={"email": email})
        assert response.status_code == 400
        assert "already signed up" in response.json()["detail"]
        assert activities["Chess Club"]["participants"].count(email) == 1


class TestUnregister:
    def test_unregister_removes_participant(self, client):
        email = "michael@mergington.edu"
        assert email in activities["Chess Club"]["participants"]
        response = client.delete(
            "/activities/Chess Club/unregister", params={"email": email})
        assert response.status_code == 200
        assert email in response.json()["message"]
        assert email not in activities["Chess Club"]["participants"]

    def test_unregister_unknown_activity_returns_404(self, client):
        response = client.delete(
            "/activities/Nonexistent Club/unregister",
            params={"email": "someone@mergington.edu"})
        assert response.status_code == 404
        assert response.json()["detail"] == "Activity not found"

    def test_unregister_not_signed_up_returns_404(self, client):
        response = client.delete(
            "/activities/Chess Club/unregister",
            params={"email": "notsignedup@mergington.edu"})
        assert response.status_code == 404
        assert response.json()["detail"] == (
            "Student is not signed up for this activity")


class TestStateIsolation:
    def test_signup_from_other_test_does_not_leak(self, client):
        # Participants added in earlier tests must have been reset
        assert "newstudent@mergington.edu" not in (
            activities["Chess Club"]["participants"])
        assert "michael@mergington.edu" in (
            activities["Chess Club"]["participants"])
