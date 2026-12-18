import datetime
import os
import re
import unittest
import zipfile
from unittest.mock import MagicMock, patch

import modules.db_backup as db_backup


class FakeBackupCursor:
    def __init__(self):
        self._one = None
        self._rows = []

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def execute(self, query, params=None):
        q = " ".join(query.split())
        if q.startswith("SELECT current_database()"):
            self._one = ("savings_db", "public", "PostgreSQL 16.2")
        elif "FROM information_schema.tables" in q:
            self._rows = [("financial_status",), ("type_of_fund",)]
        elif q.startswith('SELECT COUNT(*) FROM "public"."financial_status"'):
            self._one = (479,)
        elif q.startswith('SELECT COUNT(*) FROM "public"."type_of_fund"'):
            self._one = (6,)

    def fetchone(self):
        return self._one

    def fetchall(self):
        return self._rows


class FakeBackupConn:
    def cursor(self):
        return FakeBackupCursor()

    def close(self):
        pass


class TestDbBackup(unittest.TestCase):
    def test_create_database_backup_zip_success(self):
        fixed_now = datetime.datetime(2026, 12, 18, 10, 42, 5)

        def fake_pg_dump(dsn, connect_kwargs, dump_path):
            with open(dump_path, "w", encoding="utf-8") as fh:
                fh.write("-- PostgreSQL database dump\nCREATE TABLE test_tbl (id INT);\n")

        with patch.object(db_backup.fs, "_get_db_config", return_value=("postgresql://localhost/savings_db", {})), \
             patch.object(db_backup.fs, "_open_connection", return_value=FakeBackupConn()), \
             patch.object(db_backup, "_run_pg_dump", side_effect=fake_pg_dump):
            result = db_backup.create_database_backup_zip(now=fixed_now)

        try:
            self.assertEqual(result["zip_name"], "2026-12-18-10-42-05.zip")
            self.assertTrue(re.match(r"^\d{4}-\d{2}-\d{2}-\d{2}-\d{2}-\d{2}\.zip$", result["zip_name"]))
            self.assertTrue(os.path.exists(result["zip_path"]))
            with zipfile.ZipFile(result["zip_path"], "r") as zf:
                names = set(zf.namelist())
                self.assertIn("backup_2026-12-18-10-42-05.sql", names)
                self.assertIn("backup_summary.txt", names)
                self.assertIn("restore_guide.txt", names)
                summary = zf.read("backup_summary.txt").decode("utf-8")
                self.assertIn("savings_db", summary)
                self.assertIn("public", summary)
                self.assertIn("PostgreSQL 16.2", summary)
                self.assertIn("financial_status: 479", summary)
                self.assertIn("type_of_fund: 6", summary)
                guide = zf.read("restore_guide.txt").decode("utf-8")
                self.assertIn("createdb", guide)
                self.assertIn("psql", guide)
                self.assertIn("backup_2026-12-18-10-42-05.sql", guide)
                self.assertIn("Troubleshooting", guide)
                self.assertIn("psql:backup_2026-12-18-10-42-05.sql: error: invalid command \\restrict", guide)
                self.assertIn(r"grep -vE '^\\(un)?restrict ' backup_2026-12-18-10-42-05.sql > backup_clean.sql", guide)
                self.assertIn(r"grep -vE '^\\(un)?restrict ' backup_2026-12-18-10-42-05.sql | psql -U <username> -d <new_database_name>", guide)
                self.assertIn("Upgrade the local psql client", guide)
        finally:
            db_backup.cleanup_backup_dir(result["temp_dir"])
            self.assertFalse(os.path.exists(result["temp_dir"]))

    def test_missing_pg_dump_cleans_up_temp_dir(self):
        with patch.object(db_backup.fs, "_get_db_config", return_value=("postgresql://localhost/savings_db", {})), \
             patch.object(db_backup.fs, "_open_connection", return_value=FakeBackupConn()), \
             patch.object(db_backup.shutil, "which", return_value=None):
            with self.assertRaises(db_backup.DatabaseBackupError) as ctx:
                db_backup.create_database_backup_zip()
            self.assertIn("pg_dump", str(ctx.exception))

    def test_oversized_zip_raises_and_cleans_up(self):
        def fake_pg_dump(dsn, connect_kwargs, dump_path):
            with open(dump_path, "w", encoding="utf-8") as fh:
                fh.write("-- dump\n")

        with patch.object(db_backup.fs, "_get_db_config", return_value=("postgresql://localhost/savings_db", {})), \
             patch.object(db_backup.fs, "_open_connection", return_value=FakeBackupConn()), \
             patch.object(db_backup, "_run_pg_dump", side_effect=fake_pg_dump), \
             patch.object(db_backup, "TELEGRAM_MAX_DOCUMENT_BYTES", 10):
            with self.assertRaises(db_backup.DatabaseBackupError) as ctx:
                db_backup.create_database_backup_zip()
            self.assertIn("50 MB", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
