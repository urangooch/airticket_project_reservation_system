import os
import unittest
from unittest.mock import MagicMock, patch

from mysql.connector import IntegrityError

from airticket import app
from booking import BookingError, reserve


class AppTests(unittest.TestCase):
    def setUp(self):
        app.config["TESTING"] = True
        self.client = app.test_client()

    def test_templates(self):
        for name in app.jinja_env.list_templates():
            app.jinja_env.get_template(name)
        for path in ["/", "/login", "/register"]:
            self.assertEqual(self.client.get(path).status_code, 200)

    def test_passengers_require_staff(self):
        self.assertEqual(self.client.post("/passengers").status_code, 403)

    @patch.dict(os.environ, STAFF_KEY="local-test")
    @patch("database.mysql.connector.connect")
    def test_staff_registration(self, connect):
        db = connect.return_value
        response = self.client.post(
            "/registerAuth",
            data=dict(
                username="test",
                password="test",
                role="staff",
                first_name="Test",
                last_name="User",
                airline="Example",
                staff_key="local-test",
                staff_date_of_birth="1995-02-03",
            ),
        )
        self.assertEqual(response.status_code, 302)
        values = db.cursor.return_value.execute.call_args_list[0].args[1]
        self.assertEqual(values[4], "1995-02-03")
        db.commit.assert_called_once()
        db.close.assert_called_once()

    @patch("database.mysql.connector.connect")
    def test_staff_report_scope(self, connect):
        with self.client.session_transaction() as session:
            session.update(
                user="staff", role="staff", permissions=["admin"], airline="Example"
            )
        cursor = connect.return_value.cursor.return_value
        cursor.fetchall.return_value = []
        self.assertEqual(self.client.get("/admin_analytics").status_code, 200)
        self.assertEqual(cursor.execute.call_count, 7)
        for call in cursor.execute.call_args_list:
            self.assertEqual(call.args[1], ("Example",))


class BookingTests(unittest.TestCase):
    def setUp(self):
        self.db = MagicMock()
        self.cursor = self.db.cursor.return_value.__enter__.return_value
        self.cursor.lastrowid = 42

    def test_purchase_uses_generated_id(self):
        self.cursor.fetchone.side_effect = [(10,), (0, 0)]
        reserve(self.db, "Example", "1", "customer")
        self.assertIn("FOR UPDATE", self.cursor.execute.call_args_list[0].args[0])
        self.assertEqual(self.cursor.execute.call_args.args[1], ("customer", None, 42))
        self.db.commit.assert_called_once()

    def test_full_or_duplicate(self):
        for counts in [(10, 0), (1, 1)]:
            self.cursor.fetchone.side_effect = [(10,), counts]
            with self.assertRaises(BookingError):
                reserve(self.db, "Example", "1", "customer")
        self.db.commit.assert_not_called()
        self.assertEqual(self.db.rollback.call_count, 2)

    def test_unauthorized_agent(self):
        self.cursor.fetchone.side_effect = [(10,), None]
        with self.assertRaises(BookingError):
            reserve(self.db, "Example", "1", "customer", "agent")
        self.db.commit.assert_not_called()

    def test_failed_purchase_rolls_back_ticket(self):
        self.cursor.fetchone.side_effect = [(10,), (0, 0)]
        self.cursor.execute.side_effect = [None, None, None, IntegrityError()]
        with self.assertRaises(IntegrityError):
            reserve(self.db, "Example", "1", "customer")
        self.db.rollback.assert_called_once()
        self.db.commit.assert_not_called()
