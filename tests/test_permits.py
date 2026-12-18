import sqlite3
import tempfile
import unittest
from pathlib import Path

from src.api import dispatch
from src.db import connect, init_db
from src.permits import next_status


class StateTests(unittest.TestCase):
    def test_allowed_transitions(self):
        self.assertEqual(next_status("Submitted", "approve", zone_open=True), "Approved")
        self.assertEqual(next_status("Submitted", "reject"), "Rejected")
        self.assertEqual(next_status("Submitted", "cancel"), "Cancelled")
        self.assertEqual(next_status("Approved", "cancel"), "Cancelled")
        self.assertEqual(next_status("Approved", "expire", validity_ended=True), "Expired")

    def test_approve_after_cancel_refused(self):
        with self.assertRaises(ValueError):
            next_status("Cancelled", "approve", zone_open=True)

    def test_guards(self):
        with self.assertRaises(ValueError):
            next_status("Submitted", "approve", zone_open=False)
        with self.assertRaises(ValueError):
            next_status("Approved", "expire", validity_ended=False)


class ApiTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name) / "parking.db"
        self.db = connect(self.path)
        init_db(self.db)
        self.payload = {"driver_id": 1, "vehicle_id": 1, "parking_zone_id": 1, "permit_type_id": 1}

    def tearDown(self):
        self.db.close()
        self.temp.cleanup()

    def count(self, table):
        return self.db.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]

    def test_options(self):
        status, result = dispatch(self.db, "GET", "/options?driver_id=1")
        self.assertEqual(status, 200)
        self.assertEqual([v["id"] for v in result["vehicles"]], [1])

    def test_success_and_persistence(self):
        status, permit = dispatch(self.db, "POST", "/permits", self.payload)
        self.assertEqual(status, 201)
        self.assertEqual(permit["status"], "Submitted")
        notification = self.db.execute("SELECT * FROM outbox WHERE permit_id = ?", (permit["id"],)).fetchone()
        self.assertEqual(notification["recipient"], "officer@example.test")
        self.assertIsNone(notification["sent_at"])
        # Close the database and reopen it (equivalent to an API restart).
        self.db.close()
        self.db = connect(self.path)
        init_db(self.db)
        self.assertEqual(dispatch(self.db, "GET", f"/permits/{permit['id']}"), (200, permit))

    def test_duplicate(self):
        _, permit = dispatch(self.db, "POST", "/permits", self.payload)
        status, error = dispatch(self.db, "POST", "/permits", self.payload)
        self.assertEqual(status, 409)
        self.assertEqual(error["permit_id"], permit["id"])
        self.assertEqual(self.count("permits"), 1)
        self.assertEqual(self.count("outbox"), 1)

    def test_wrong_owner(self):
        status, _ = dispatch(self.db, "POST", "/permits", {**self.payload, "vehicle_id": 2})
        self.assertEqual(status, 400)
        self.assertEqual(self.count("permits"), 0)
        self.assertEqual(self.count("outbox"), 0)

    def test_closed_zone(self):
        status, _ = dispatch(self.db, "POST", "/permits", {**self.payload, "parking_zone_id": 2})
        self.assertEqual(status, 409)
        self.assertEqual(self.count("permits"), 0)

    def test_database_enforces_one_active_permit(self):
        dispatch(self.db, "POST", "/permits", self.payload)
        with self.assertRaises(sqlite3.IntegrityError):
            with self.db:
                self.db.execute("""
                    INSERT INTO permits (vehicle_id, parking_zone_id, permit_type_id, requested_at, status)
                    VALUES (1, 1, 1, '2026-01-01', 'Approved')
                """)
        self.assertEqual(self.count("permits"), 1)

    def test_invalid_type(self):
        status, _ = dispatch(self.db, "POST", "/permits", {**self.payload, "permit_type_id": 99})
        self.assertEqual(status, 400)
        self.assertEqual(self.count("permits"), 0)


if __name__ == "__main__":
    unittest.main()
