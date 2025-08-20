import unittest
from app import create_app
from app.extensions import db

class MechanicTests(unittest.TestCase):
    def setUp(self):
        self.app = create_app(testing=True)
        self.app.testing = True
        self.client = self.app.test_client()
        with self.app.app_context():
            db.create_all()
        # register + login to get token
        self.client.post("/customers/", json={"name": "Jane", "email": "jane@example.com", "password": "secret123"})
        login = self.client.post("/customers/login", json={"email": "jane@example.com", "password": "secret123"}).get_json()
        self.token = login["token"]
        # create one mechanic
        self.client.post("/mechanics/", json={"name": "Mike", "specialty": "Brakes"}, headers={"Authorization": self.token})

    def tearDown(self):
        with self.app.app_context():
            db.drop_all()

    def test_list_mechanics(self):
        r = self.client.get("/mechanics/", headers={"Authorization": self.token})
        self.assertEqual(r.status_code, 200)
        self.assertTrue(len(r.get_json()) >= 1)

    def test_create_mechanic_validation(self):
        r = self.client.post("/mechanics/", json={"name": "", "specialty": ""}, headers={"Authorization": self.token})
        self.assertEqual(r.status_code, 400)

    def test_get_update_delete_mechanic(self):
        # get id 1
        g = self.client.get("/mechanics/1", headers={"Authorization": self.token})
        self.assertEqual(g.status_code, 200)
        # update
        u = self.client.put("/mechanics/1", json={"name": "Mike Updated", "specialty": "Engine"}, headers={"Authorization": self.token})
        self.assertEqual(u.status_code, 200)
        # delete
        d = self.client.delete("/mechanics/1", headers={"Authorization": self.token})
        self.assertEqual(d.status_code, 204)

if __name__ == "__main__":
    unittest.main()
