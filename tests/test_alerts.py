from datetime import datetime, timezone
import os
import unittest
from unittest.mock import patch

from flask import Flask

import modules.alerts as alerts_mod


class _FakeCursor:
    def __init__(self, rows):
        self.rows = rows
        self.last_query = ""
        self.last_params = None
        self.rowcount = 0
        self._result = []

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def execute(self, sql, params=None):
        self.last_query = sql
        self.last_params = params
        upper = " ".join(sql.split()).upper()

        if upper.startswith("SELECT COUNT(*) FROM ALERTS"):
            self._result = [(len(self.rows),)]
        elif upper.startswith("SELECT ID, ALERT_TYPE, ALERT_MESSAGE, CREATED_AT FROM ALERTS"):
            order_desc = "DESC" in upper
            if "ORDER BY ALERT_TYPE" in upper:
                key_fn = lambda r: (r[1], r[0])
            elif "ORDER BY ALERT_MESSAGE" in upper:
                key_fn = lambda r: (r[2], r[0])
            else:
                key_fn = lambda r: (r[3], r[0])
            sorted_rows = sorted(self.rows, key=key_fn, reverse=order_desc)
            limit, offset = params
            self._result = sorted_rows[offset : offset + limit]
        elif upper.startswith("INSERT INTO ALERTS"):
            alert_type, alert_message = params
            next_id = max((r[0] for r in self.rows), default=0) + 1
            new_row = (next_id, alert_type, alert_message, datetime(2026, 12, 18, 12, 0, next_id, tzinfo=timezone.utc))
            self.rows.append(new_row)
            self._result = [new_row]
        elif upper.startswith("DELETE FROM ALERTS WHERE ID = %S"):
            target_id = params[0]
            match = [r for r in self.rows if r[0] == target_id]
            if match:
                self.rows[:] = [r for r in self.rows if r[0] != target_id]
                self._result = [(target_id,)]
                self.rowcount = 1
            else:
                self._result = []
                self.rowcount = 0
        elif upper.startswith("DELETE FROM ALERTS"):
            self.rowcount = len(self.rows)
            self.rows.clear()
            self._result = []

    def fetchone(self):
        return self._result[0] if self._result else None

    def fetchall(self):
        return list(self._result)


class _FakeConn:
    def __init__(self, rows):
        self.rows = rows
        self.committed = False
        self.closed = False

    def cursor(self):
        return _FakeCursor(self.rows)

    def commit(self):
        self.committed = True

    def close(self):
        self.closed = True


class TestAlerts(unittest.TestCase):
    def setUp(self):
        self.app = Flask(__name__)
        self.app.secret_key = "test-secret"
        self.app.register_blueprint(alerts_mod.bp)
        self.client = self.app.test_client()
        self.rows = [
            (1, "INFO", "Server started", datetime(2026, 12, 18, 10, 0, 0, tzinfo=timezone.utc)),
            (2, "WARN", "High RAM\nThreshold: 85%", datetime(2026, 12, 18, 11, 0, 0, tzinfo=timezone.utc)),
            (3, "ERROR", "Disk full", datetime(2026, 12, 18, 12, 0, 0, tzinfo=timezone.utc)),
        ]
        alerts_mod._schema_initialized = True

    def _fake_conn(self):
        return _FakeConn(self.rows)

    def test_list_alerts_default_sort_and_pagination(self):
        with patch.object(alerts_mod.fs, "_open_connection", side_effect=self._fake_conn), patch.dict(
            os.environ, {}, clear=True
        ):
            res = self.client.get("/api/v1/alerts?page=1&page_size=2")
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertEqual(data["total_count"], 3)
        self.assertEqual(data["page"], 1)
        self.assertEqual(data["page_size"], 2)
        self.assertEqual(data["total_pages"], 2)
        self.assertEqual([a["id"] for a in data["alerts"]], [3, 2])

    def test_list_alerts_custom_sort_and_invalid_params(self):
        with patch.object(alerts_mod.fs, "_open_connection", side_effect=self._fake_conn), patch.dict(
            os.environ, {}, clear=True
        ):
            res = self.client.get("/api/v1/alerts?sort_by=alert_type&sort_order=asc")
            bad = self.client.get("/api/v1/alerts?sort_by=invalid_col")
        self.assertEqual(res.status_code, 200)
        self.assertEqual([a["alert_type"] for a in res.get_json()["alerts"]], ["ERROR", "INFO", "WARN"])
        self.assertEqual(bad.status_code, 400)

    def test_create_alert_validation_and_success(self):
        with patch.object(alerts_mod.fs, "_open_connection", side_effect=self._fake_conn), patch.dict(
            os.environ, {}, clear=True
        ):
            ok = self.client.post(
                "/api/v1/alerts",
                json={"alert_type": "error", "alert_message": "Line 1\nLine 2"},
            )
            bad_type = self.client.post(
                "/api/v1/alerts",
                json={"alert_type": "DEBUG", "alert_message": "Oops"},
            )
            bad_msg = self.client.post(
                "/api/v1/alerts",
                json={"alert_type": "INFO", "alert_message": "   "},
            )
        self.assertEqual(ok.status_code, 201)
        self.assertEqual(ok.get_json()["alert"]["alert_type"], "ERROR")
        self.assertEqual(ok.get_json()["alert"]["alert_message"], "Line 1\nLine 2")
        self.assertEqual(bad_type.status_code, 400)
        self.assertEqual(bad_msg.status_code, 400)

    def test_auth_requires_api_key_or_session_when_configured(self):
        with patch.object(alerts_mod.fs, "_open_connection", side_effect=self._fake_conn), patch.dict(
            os.environ, {"API_KEY": "secret-key", "ALLOWED_USER_EMAIL": "admin@example.com"}
        ):
            unauth = self.client.get("/api/v1/alerts")
            with_key = self.client.get("/api/v1/alerts", headers={"X-API-Key": "secret-key"})
            with self.client.session_transaction() as sess:
                sess["user_email"] = "admin@example.com"
            with_sess = self.client.get("/api/v1/alerts")

        self.assertEqual(unauth.status_code, 401)
        self.assertEqual(with_key.status_code, 200)
        self.assertEqual(with_sess.status_code, 200)

    def test_delete_single_and_clear_all(self):
        with patch.object(alerts_mod.fs, "_open_connection", side_effect=self._fake_conn), patch.dict(
            os.environ, {}, clear=True
        ):
            missing = self.client.delete("/api/v1/alerts/999")
            deleted = self.client.delete("/api/v1/alerts/2")
            cleared = self.client.delete("/api/v1/alerts")

        self.assertEqual(missing.status_code, 404)
        self.assertEqual(deleted.status_code, 200)
        self.assertEqual(deleted.get_json()["deleted_id"], 2)
        self.assertEqual(cleared.status_code, 200)
        self.assertEqual(cleared.get_json()["deleted_count"], 2)
        self.assertEqual(self.rows, [])

    def test_ui_contains_alerts_tab_theme_toggle_and_confirmation_modal(self):
        base = os.path.dirname(os.path.dirname(__file__))
        with open(os.path.join(base, "static", "index.html"), "r", encoding="utf-8") as f:
            html = f.read()
        with open(os.path.join(base, "static", "style.css"), "r", encoding="utf-8") as f:
            css = f.read()

        self.assertIn('data-tab="alerts"', html)
        self.assertIn("Triggered Alerts", html)
        self.assertIn('id="tab-alerts"', html)
        self.assertIn('id="theme-toggle-btn"', html)
        self.assertIn('id="alerts-clear-all-btn"', html)
        self.assertIn('id="alerts-confirm-modal"', html)
        self.assertNotIn('id="configured-alert-rules"', html)
        self.assertNotIn("Configured Alert Rules", html)
        self.assertNotIn("Cloudflared Start/Stop Failures", html)
        self.assertNotIn("cloudflared", html.lower())
        self.assertIn('data-tab="telegram-actions"', html)
        self.assertIn('id="tab-telegram-actions"', html)
        self.assertLess(html.index('data-tab="telegram-actions"'), html.index('data-tab="alerts"'))
        self.assertIn('<option value="30000" selected>30s</option>', html)
        self.assertIn('id="refresh-progress-bar"', html)
        self.assertIn('/static/shared-nav.css', html)
        self.assertIn('class="global-nav"', html)
        self.assertIn('class="global-nav-link active" href="/"', html)
        self.assertIn('🖥️ | Patoli MotoHub', html)
        self.assertIn('💰 | Finance Status Tracker', html)
        self.assertIn('id="moto-summary-cards"', html)
        self.assertIn('href="/finance-status"', html)
        self.assertIn("Bot Commands / Interactive Actions", html)
        self.assertIn("Automated Outbound Alerts &amp; Notifications", html)
        self.assertIn("Documentation Maintenance Rule", html)
        self.assertIn("Generated At", html)
        self.assertIn("No alerts found", html)
        self.assertIn('[data-theme="light"]', css)
        self.assertIn(".badge-info", css)
        self.assertIn(".badge-warn", css)
        self.assertIn(".badge-error", css)


if __name__ == "__main__":
    unittest.main()
