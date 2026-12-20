import datetime
import unittest
from unittest.mock import patch
from flask import Flask

import modules.financial_status as fs
import modules.prompts as prompts_mod
from modules.auth import init_auth


class FakeUniqueViolation(Exception):
    sqlstate = "23505"


class FakePromptsCursor:
    def __init__(self, conn):
        self.conn = conn
        self._rows = []
        self._one = None

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def execute(self, query, params=None):
        q = " ".join(query.split())
        if q.startswith("SELECT id, title, prompt_text, created_at, updated_at FROM prompts WHERE id = %s"):
            pid = params[0]
            self._one = self.conn.rows.get(pid)
        elif q.startswith("SELECT id, title, prompt_text, created_at, updated_at FROM prompts"):
            self._rows = list(self.conn.rows.values())
        elif q.startswith("INSERT INTO prompts"):
            title, text = params
            if any(r[1] == title for r in self.conn.rows.values()):
                raise FakeUniqueViolation("duplicate title")
            self.conn.next_id += 1
            now = datetime.datetime(2026, 12, 18, 12, 0, 0)
            row = (self.conn.next_id, title, text, now, now)
            self.conn.rows[self.conn.next_id] = row
            self._one = row
        elif q.startswith("UPDATE prompts"):
            title, text, pid = params
            if pid not in self.conn.rows:
                self._one = None
                return
            if any(r[1] == title and r[0] != pid for r in self.conn.rows.values()):
                raise FakeUniqueViolation("duplicate title")
            created = self.conn.rows[pid][3]
            updated = datetime.datetime(2026, 12, 18, 12, 5, 0)
            row = (pid, title, text, created, updated)
            self.conn.rows[pid] = row
            self._one = row
        elif q.startswith("DELETE FROM prompts"):
            pid = params[0]
            row = self.conn.rows.pop(pid, None)
            self._one = (pid,) if row else None

    def fetchall(self):
        return self._rows

    def fetchone(self):
        return self._one


class FakeTransaction:
    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False


class FakePromptsConn:
    def __init__(self):
        self.next_id = 0
        self.rows = {}

    def cursor(self):
        return FakePromptsCursor(self)

    def transaction(self):
        return FakeTransaction()

    def close(self):
        pass


class TestPromptsApi(unittest.TestCase):
    def setUp(self):
        self.app = Flask(__name__)
        self.app.config["LOGIN_DISABLED"] = True
        self.app.config["WTF_CSRF_ENABLED"] = False
        self.app.register_blueprint(prompts_mod.bp)
        init_auth(self.app)
        self.client = self.app.test_client()
        self.conn = FakePromptsConn()

    def test_crud_and_multiline_preservation(self):
        multiline = "Line 1\n  - Bullet 1\n  - Bullet 2"
        with patch.object(prompts_mod, "_get_ready_connection", return_value=self.conn):
            c1 = self.client.post("/api/v1/prompts", json={"title": "Groww AI", "promptText": multiline})
            self.assertEqual(c1.status_code, 201)
            self.assertEqual(c1.get_json()["promptText"], multiline)

            lst = self.client.get("/api/v1/prompts")
            self.assertEqual(lst.status_code, 200)
            self.assertEqual(len(lst.get_json()["items"]), 1)

            upd = self.client.put("/api/v1/prompts/1", json={"title": "Groww AI v2", "promptText": multiline + "\n- Bullet 3"})
            self.assertEqual(upd.status_code, 200)
            self.assertEqual(upd.get_json()["title"], "Groww AI v2")

            pat = self.client.patch("/api/v1/prompts/1", json={"title": "Groww AI v3"})
            self.assertEqual(pat.status_code, 200)
            self.assertEqual(pat.get_json()["title"], "Groww AI v3")
            self.assertIn("- Bullet 3", pat.get_json()["promptText"])

            dlt = self.client.delete("/api/v1/prompts/1")
            self.assertEqual(dlt.status_code, 200)
            self.assertTrue(dlt.get_json()["deleted"])

    def test_validation_and_duplicate_title_on_insert_and_update(self):
        with patch.object(prompts_mod, "_get_ready_connection", return_value=self.conn):
            self.assertEqual(self.client.post("/api/v1/prompts", json={"title": "   ", "promptText": "hi"}).status_code, 400)
            self.assertEqual(self.client.post("/api/v1/prompts", json={"title": "A", "promptText": "   "}).status_code, 400)

            self.assertEqual(self.client.post("/api/v1/prompts", json={"title": "P1", "promptText": "Body 1"}).status_code, 201)
            self.assertEqual(self.client.post("/api/v1/prompts", json={"title": "P2", "promptText": "Body 2"}).status_code, 201)

            dup_insert = self.client.post("/api/v1/prompts", json={"title": "P1", "promptText": "Other"})
            self.assertEqual(dup_insert.status_code, 409)

            dup_update = self.client.put("/api/v1/prompts/2", json={"title": "P1", "promptText": "Body 2"})
            self.assertEqual(dup_update.status_code, 409)

            self.assertEqual(self.client.put("/api/v1/prompts/999", json={"title": "X", "promptText": "Y"}).status_code, 404)
            self.assertEqual(self.client.delete("/api/v1/prompts/999").status_code, 404)

    def test_database_unavailable_returns_503(self):
        with patch.object(prompts_mod, "_get_ready_connection", side_effect=fs.DatabaseUnavailableError("DB down")):
            resp = self.client.get("/api/v1/prompts")
        self.assertEqual(resp.status_code, 503)


if __name__ == "__main__":
    unittest.main()
