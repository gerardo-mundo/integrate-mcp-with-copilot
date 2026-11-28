import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from fastapi.testclient import TestClient

from src import app as app_module


class TeacherAuthorizationTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.credentials_file = Path(self.temp_dir.name) / "teachers.json"
        self.salt = b"test-salt-for-teachers"
        password_hash = hashlib.pbkdf2_hmac(
            "sha256", b"correct-password", self.salt, 600_000
        ).hex()
        self.credentials_file.write_text(
            json.dumps(
                {
                    "teachers": [
                        {
                            "username": "teacher",
                            "salt": self.salt.hex(),
                            "password_hash": password_hash,
                        }
                    ]
                }
            ),
            encoding="utf-8",
        )
        self.original_teachers_file = app_module.TEACHERS_FILE
        app_module.TEACHERS_FILE = self.credentials_file
        app_module.active_sessions.clear()
        self.client = TestClient(app_module.app)

    def tearDown(self):
        app_module.TEACHERS_FILE = self.original_teachers_file
        app_module.active_sessions.clear()
        self.temp_dir.cleanup()

    def test_activity_list_is_public_but_registration_requires_login(self):
        self.assertEqual(self.client.get("/activities").status_code, 200)

        signup = self.client.post(
            "/activities/Chess%20Club/signup?email=new-student%40example.edu"
        )
        unregister = self.client.delete(
            "/activities/Chess%20Club/unregister?email=michael%40mergington.edu"
        )

        self.assertEqual(signup.status_code, 401)
        self.assertEqual(unregister.status_code, 401)
        self.assertNotIn(
            "new-student@example.edu",
            self.client.get("/activities").json()["Chess Club"]["participants"],
        )

    def test_teacher_can_register_and_unregister_students(self):
        login = self.client.post(
            "/auth/login",
            json={"username": "teacher", "password": "correct-password"},
        )

        self.assertEqual(login.status_code, 200)
        self.assertIn("httponly", login.headers["set-cookie"].lower())
        self.assertIn("samesite=strict", login.headers["set-cookie"].lower())

        signup = self.client.post(
            "/activities/Chess%20Club/signup?email=new-student%40example.edu"
        )
        unregister = self.client.delete(
            "/activities/Chess%20Club/unregister?email=new-student%40example.edu"
        )

        self.assertEqual(signup.status_code, 200)
        self.assertEqual(unregister.status_code, 200)
        self.assertNotIn(
            "new-student@example.edu",
            self.client.get("/activities").json()["Chess Club"]["participants"],
        )

        logout = self.client.post("/auth/logout")
        self.assertEqual(logout.status_code, 200)
        self.assertEqual(
            self.client.post(
                "/activities/Chess%20Club/signup?email=another%40example.edu"
            ).status_code,
            401,
        )

    def test_login_rejects_invalid_password(self):
        response = self.client.post(
            "/auth/login",
            json={"username": "teacher", "password": "incorrect-password"},
        )

        self.assertEqual(response.status_code, 401)
        self.assertNotIn("teacher_session", self.client.cookies)


if __name__ == "__main__":
    unittest.main()
