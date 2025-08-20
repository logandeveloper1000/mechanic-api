import unittest
from app import create_app
from app.extensions import db

class CustomerTests(unittest.TestCase):
    def setUp(self):
        self.app = create_app(testing=True)
        self.app.testing = True
        self.client = self.app.test_client()
        with self.app.app_context():
            db.create_all()

    def tearDown(self):
        with self.app.app_context():
            db.drop_all()

    def register(self, name="Jane", email="jane@example.com", password="secret123"):
        return self.client.post("/customers/", json={"name": name, "email": email, "password": password})

    def login(self, email="jane@example.com", password="secret123"):
        return self.client.post("/customers/login", json={"email": email, "password": password})

    def test_register_success(self):
        r = self.register()
        self.assertEqual(r.status_code, 201)
        self.assertIn("email", r.get_json())

    def test_register_duplicate_email(self):
        self.register()
        r = self.register()
        self.assertEqual(r.status_code, 400)

    def test_login_success(self):
        self.register()
        r = self.login()
        self.assertEqual(r.status_code, 200)
        self.assertIn("token", r.get_json())

    def test_me_requires_auth(self):
        r = self.client.get("/customers/me")
        self.assertEqual(r.status_code, 401)

    def test_me_with_token(self):
        self.register()
        token = self.login().get_json()["token"]
        r = self.client.get("/customers/me", headers={"Authorization": token})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.get_json()["email"], "jane@example.com")

if __name__ == "__main__":
    unittest.main()
