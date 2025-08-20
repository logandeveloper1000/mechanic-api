import unittest
from app import create_app
from app.extensions import db

class TicketTests(unittest.TestCase):
    def setUp(self):
        self.app = create_app(testing=True)
        self.app.testing = True
        self.client = self.app.test_client()
        with self.app.app_context():
            db.create_all()
        # register + login + seed mechanic
        self.client.post("/customers/", json={"name": "Jane", "email": "jane@example.com", "password": "secret123"})
        login = self.client.post("/customers/login", json={"email": "jane@example.com", "password": "secret123"}).get_json()
        self.token = login["token"]
        self.client.post("/mechanics/", json={"name": "Mike", "specialty": "Brakes"}, headers={"Authorization": self.token})

    def tearDown(self):
        with self.app.app_context():
            db.drop_all()

    def test_create_ticket(self):
        r = self.client.post("/service-tickets/", json={
            "title": "Noise on front wheel",
            "description": "Clicking noise when braking",
            "mechanic_id": 1
        }, headers={"Authorization": self.token})
        self.assertEqual(r.status_code, 201)
        self.assertEqual(r.get_json()["status"], "open")

    def test_create_ticket_validation_negative(self):
        r = self.client.post("/service-tickets/", json={"title": "x"}, headers={"Authorization": self.token})
        self.assertEqual(r.status_code, 400)

    def test_list_get_update_delete_ticket(self):
        self.client.post("/service-tickets/", json={
            "title": "Oil change",
            "description": "Synthetic",
            "mechanic_id": 1
        }, headers={"Authorization": self.token})
        # list
        l = self.client.get("/service-tickets/", headers={"Authorization": self.token})
        we = l.get_json()
        self.assertEqual(l.status_code, 200)
        # get
        g = self.client.get("/service-tickets/1", headers={"Authorization": self.token})
        self.assertEqual(g.status_code, 200)
        # update
        u = self.client.put("/service-tickets/1", json={"status": "closed"}, headers={"Authorization": self.token})
        self.assertEqual(u.status_code, 200)
        # delete
        d = self.client.delete("/service-tickets/1", headers={"Authorization": self.token})
        self.assertEqual(d.status_code, 204)

if __name__ == "__main__":
    unittest.main()
