import unittest

from fastapi.testclient import TestClient

from src import app as app_module


class UnregisterFromActivityTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app_module.app)
        self.original_participants = app_module.activities["Chess Club"]["participants"][:]

    def tearDown(self):
        app_module.activities["Chess Club"]["participants"][:] = self.original_participants

    def test_signup_is_visible_in_uncached_activities_response(self):
        email = "refresh-check@mergington.edu"

        signup_response = self.client.post(
            "/activities/Chess%20Club/signup",
            params={"email": email},
        )
        activities_response = self.client.get("/activities")

        self.assertEqual(signup_response.status_code, 200)
        self.assertEqual(activities_response.headers["cache-control"], "no-store")
        self.assertIn(email, activities_response.json()["Chess Club"]["participants"])

    def test_unregister_removes_participant(self):
        email = "test-student@mergington.edu"
        app_module.activities["Chess Club"]["participants"].append(email)

        response = self.client.delete(
            "/activities/Chess%20Club/signup",
            params={"email": email},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(),
            {"message": f"Unregistered {email} from Chess Club"},
        )
        self.assertNotIn(email, app_module.activities["Chess Club"]["participants"])

    def test_unregister_returns_not_found_for_missing_participant(self):
        response = self.client.delete(
            "/activities/Chess%20Club/signup",
            params={"email": "not-registered@mergington.edu"},
        )

        self.assertEqual(response.status_code, 404)
        self.assertEqual(
            response.json()["detail"],
            "Student is not signed up for this activity",
        )

    def test_unregister_returns_not_found_for_missing_activity(self):
        response = self.client.delete(
            "/activities/Unknown%20Club/signup",
            params={"email": "student@mergington.edu"},
        )

        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json()["detail"], "Activity not found")


if __name__ == "__main__":
    unittest.main()
