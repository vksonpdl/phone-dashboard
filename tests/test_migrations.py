import unittest
from unittest.mock import patch

import modules.financial_status as fs
from migrations.migrate_fixed_to_emergency_fund import run_migration


class FakeMigrationCursor:
    def __init__(self, conn):
        self.conn = conn
        self._one = None
        self.rowcount = 0

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def execute(self, query, params=None):
        q = " ".join(query.split())
        self.conn.executed.append((q, params))
        self.rowcount = 0

        if q.startswith("SELECT id FROM type_of_fund WHERE name = %s"):
            name = params[0]
            if name == "Fixed":
                self._one = (self.conn.fixed_id,) if self.conn.fixed_id is not None else None
            elif name == "Emergency Fund":
                self._one = (self.conn.emergency_id,)
        elif q.startswith("UPDATE financial_status AS ef"):
            self.rowcount = self.conn.collisions
        elif q.startswith("UPDATE financial_status SET type_of_fund_id"):
            self.rowcount = self.conn.fixed_rows
        elif q.startswith("DELETE FROM type_of_fund WHERE id = %s"):
            self.conn.deleted_fixed_id = params[0]

    def fetchone(self):
        return self._one


class FakeTx:
    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False


class FakeMigrationConn:
    def __init__(self, fixed_id=6, emergency_id=2, fixed_rows=3, collisions=0):
        self.fixed_id = fixed_id
        self.emergency_id = emergency_id
        self.fixed_rows = fixed_rows
        self.collisions = collisions
        self.deleted_fixed_id = None
        self.executed = []
        self.closed = False

    def cursor(self):
        return FakeMigrationCursor(self)

    def transaction(self):
        return FakeTx()

    def close(self):
        self.closed = True


class TestFixedMigration(unittest.TestCase):
    def test_migrates_fixed_records_and_removes_fixed_fund_type(self):
        conn = FakeMigrationConn(fixed_id=6, emergency_id=2, fixed_rows=4, collisions=1)
        with patch("migrations.migrate_fixed_to_emergency_fund._get_ready_connection", return_value=conn):
            result = run_migration()

        self.assertTrue(result["migrated"])
        self.assertEqual(result["reassociated"], 4)
        self.assertEqual(result["merged"], 1)
        self.assertFalse(result["skipped"])
        self.assertEqual(conn.deleted_fixed_id, 6)
        self.assertTrue(conn.closed)

    def test_idempotent_when_fixed_already_removed(self):
        conn = FakeMigrationConn(fixed_id=None)
        with patch("migrations.migrate_fixed_to_emergency_fund._get_ready_connection", return_value=conn):
            result = run_migration()

        self.assertFalse(result["migrated"])
        self.assertFalse(result["skipped"])
        self.assertIsNone(conn.deleted_fixed_id)
        self.assertTrue(conn.closed)

    def test_skips_gracefully_when_database_unavailable(self):
        with patch(
            "migrations.migrate_fixed_to_emergency_fund._get_ready_connection",
            side_effect=fs.DatabaseUnavailableError("DB not configured"),
        ):
            result = run_migration()

        self.assertFalse(result["migrated"])
        self.assertTrue(result["skipped"])


if __name__ == "__main__":
    unittest.main()
