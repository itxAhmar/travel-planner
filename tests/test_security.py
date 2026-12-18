"""Regression tests: CSRF, admin authorization, password policy, no default admin."""
import os
import re
import sys
import tempfile
import unittest

_tmp = tempfile.mkdtemp()
os.environ["DATABASE_URL"] = "sqlite:///" + os.path.join(_tmp, "test.db")
os.environ["SECRET_KEY"] = "test-secret-key"
os.environ.pop("ADMIN_PASSWORD", None)
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import app as travel  # noqa: E402
from werkzeug.security import generate_password_hash  # noqa: E402


def csrf_from(html):
    m = re.search(r'name="csrf_token" value="([^"]+)"', html)
    assert m, "csrf token not found in page"
    return m.group(1)


class SecurityTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        travel.app.config["TESTING"] = True
        with travel.app.app_context():
            travel.db.drop_all()
            travel.init_db()  # no ADMIN_PASSWORD -> no admin seeded
            admin = travel.User(username="boss", email="boss@example.com",
                                password=generate_password_hash("BossPass123"),
                                is_admin=True)
            user = travel.User(username="ali", email="ali@example.com",
                               password=generate_password_hash("AliPass1234"),
                               is_admin=False)
            travel.db.session.add_all([admin, user])
            travel.db.session.commit()
            booking = travel.Booking(username="ali", destination="Hunza",
                                     transport="Bus", hotel="Budget Hotel (3 Star)",
                                     total=1000, payment_method="Cash",
                                     status="pending")
            travel.db.session.add(booking)
            travel.db.session.commit()
            cls.booking_id = booking.id
            cls.user_id = user.id

    def login(self, client, username, password):
        token = csrf_from(client.get("/login").get_data(as_text=True))
        return client.post("/login", data={
            "username": username, "password": password, "csrf_token": token})

    def test_no_default_admin_seeded(self):
        with travel.app.app_context():
            self.assertIsNone(
                travel.User.query.filter_by(username="admin").first())

    def test_weak_password_rejected(self):
        client = travel.app.test_client()
        token = csrf_from(client.get("/register").get_data(as_text=True))
        client.post("/register", data={
            "username": "weakling", "email": "w@example.com",
            "password": "abc1", "csrf_token": token})
        with travel.app.app_context():
            self.assertIsNone(
                travel.User.query.filter_by(username="weakling").first())

    def test_get_mutations_not_allowed(self):
        client = travel.app.test_client()
        self.login(client, "boss", "BossPass123")
        for url in (f"/admin/approve/{self.booking_id}",
                    f"/admin/delete-user/{self.user_id}",
                    "/admin/toggle-destination/1",
                    f"/user/cancel/{self.booking_id}", "/logout"):
            self.assertEqual(client.get(url).status_code, 405, url)

    def test_csrf_rejection_and_admin_post_works_with_token(self):
        client = travel.app.test_client()
        self.login(client, "boss", "BossPass123")
        # Missing CSRF token -> 400, booking unchanged.
        resp = client.post(f"/admin/approve/{self.booking_id}", data={})
        self.assertEqual(resp.status_code, 400)
        with travel.app.app_context():
            self.assertEqual(
                travel.db.session.get(travel.Booking, self.booking_id).status,
                "pending")
        # Valid token (from a rendered form) -> succeeds.
        token = csrf_from(client.get("/admin/bookings").get_data(as_text=True))
        resp = client.post(f"/admin/approve/{self.booking_id}",
                           data={"csrf_token": token})
        self.assertEqual(resp.status_code, 302)
        with travel.app.app_context():
            self.assertEqual(
                travel.db.session.get(travel.Booking, self.booking_id).status,
                "approved")

    def test_normal_user_cannot_use_admin_endpoints(self):
        client = travel.app.test_client()
        self.login(client, "ali", "AliPass1234")
        self.assertEqual(client.get("/admin/dashboard").status_code, 302)
        token = csrf_from(client.get("/user/dashboard").get_data(as_text=True))
        resp = client.post(f"/admin/delete-user/{self.user_id}",
                           data={"csrf_token": token})
        self.assertEqual(resp.status_code, 302)  # bounced to login
        with travel.app.app_context():
            self.assertIsNotNone(
                travel.db.session.get(travel.User, self.user_id))


if __name__ == "__main__":
    unittest.main()
