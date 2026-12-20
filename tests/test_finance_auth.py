import os
import re
import unittest
from unittest.mock import patch

from werkzeug.security import generate_password_hash

import app as main_app


class TestFinanceAuthAndCsrf(unittest.TestCase):
    def setUp(self):
        self.app = main_app.app
        self.app.config["TESTING"] = True
        self.client = self.app.test_client()
        self.env_patcher = patch.dict(
            os.environ,
            {
                "SECRET_KEY": "test-secret-key-for-unit-tests",
                "FINANCE_USER": "finance_admin",
                "FINANCE_PASS_HASH": generate_password_hash("s3cr3t-pass"),
                "FINANCE_API_TOKEN": "test-finance-bearer-token-12345",
            },
        )
        self.env_patcher.start()

    def tearDown(self):
        self.env_patcher.stop()

    @staticmethod
    def _extract_csrf(html_text):
        meta_match = re.search(
            r'<meta name="csrf-token" content="([^"]+)"', html_text
        )
        if meta_match:
            return meta_match.group(1)
        input_match = re.search(
            r'name="csrf_token"\s+value="([^"]+)"', html_text
        )
        return input_match.group(1) if input_match else ""

    def _login(self, next_path="/finance-status"):
        get_resp = self.client.get(f"/login?next={next_path}")
        self.assertEqual(get_resp.status_code, 200)
        csrf_token = self._extract_csrf(get_resp.get_data(as_text=True))
        self.assertTrue(csrf_token)
        return self.client.post(
            "/login",
            data={
                "csrf_token": csrf_token,
                "next": next_path,
                "username": "finance_admin",
                "password": "s3cr3t-pass",
            },
            follow_redirects=False,
        )

    def test_cookie_security_flags(self):
        self.assertTrue(self.app.config.get("SESSION_COOKIE_HTTPONLY"))
        self.assertEqual(self.app.config.get("SESSION_COOKIE_SAMESITE"), "Lax")

    def test_public_dashboard_and_non_finance_apis_accessible_without_login(self):
        root_resp = self.client.get("/")
        self.assertEqual(root_resp.status_code, 200)

        # Non-finance API routes must not return 401 or require Finance CSRF
        sys_resp = self.client.get("/api/v1/system")
        self.assertEqual(sys_resp.status_code, 200)

        import datetime
        from unittest.mock import MagicMock

        fake_cur = MagicMock()
        fake_cur.__enter__.return_value = fake_cur
        fake_cur.__exit__.return_value = False
        fake_cur.fetchone.side_effect = [
            (0,),
            (1, "INFO", "public test", datetime.datetime(2026, 12, 19, 0, 0, 0)),
        ]
        fake_cur.fetchall.return_value = []
        fake_conn = MagicMock()
        fake_conn.cursor.return_value = fake_cur

        with patch.dict(
            os.environ,
            {"API_KEY": "", "ALLOWED_USER_EMAIL": "", "GOOGLE_CLIENT_ID": ""},
        ), patch("modules.alerts._get_ready_connection", return_value=fake_conn):
            alerts_resp = self.client.get("/api/v1/alerts")
            self.assertEqual(alerts_resp.status_code, 200)

            post_alert = self.client.post(
                "/api/v1/alerts",
                json={"alert_type": "INFO", "alert_message": "public test"},
            )
            self.assertEqual(post_alert.status_code, 201)

    def test_finance_ui_redirects_to_login_with_next_when_logged_out(self):
        resp = self.client.get("/finance-status", follow_redirects=False)
        self.assertEqual(resp.status_code, 302)
        self.assertIn("/login?next=/finance-status", resp.headers["Location"])

    def test_finance_apis_return_401_json_when_logged_out(self):
        for method, path in [
            ("GET", "/api/v1/financial-status"),
            ("POST", "/api/v1/financial-status"),
            ("GET", "/api/v1/prompts"),
            ("POST", "/api/v1/prompts"),
        ]:
            resp = getattr(self.client, method.lower())(path)
            self.assertEqual(resp.status_code, 401)
            self.assertEqual(resp.get_json(), {"error": "Authentication required"})

    def test_invalid_login_rejected_and_valid_login_redirects_and_csrf_enforced(self):
        get_login = self.client.get("/login")
        html = get_login.get_data(as_text=True)
        self.assertIn("Back to Patoli MotoHub Dashboard", html)
        csrf_token = self._extract_csrf(html)

        bad_resp = self.client.post(
            "/login",
            data={
                "csrf_token": csrf_token,
                "username": "finance_admin",
                "password": "wrong-password",
            },
        )
        self.assertEqual(bad_resp.status_code, 401)
        self.assertIn("Invalid username or password", bad_resp.get_data(as_text=True))

        # Still locked out
        self.assertEqual(
            self.client.get("/api/v1/prompts").status_code,
            401,
        )

        # Valid login redirects to ?next=
        ok_resp = self._login(next_path="/finance-status")
        self.assertEqual(ok_resp.status_code, 302)
        self.assertTrue(ok_resp.headers["Location"].endswith("/finance-status"))

        # Finance UI now accessible with CSRF token, Logout button, and shared nav bar
        spa_resp = self.client.get("/finance-status")
        self.assertEqual(spa_resp.status_code, 200)
        spa_html = spa_resp.get_data(as_text=True)
        api_csrf = self._extract_csrf(spa_html)
        self.assertTrue(api_csrf)
        self.assertIn('action="/logout"', spa_html)
        self.assertIn('/static/shared-nav.css', spa_html)
        self.assertIn('class="global-nav"', spa_html)
        self.assertIn('class="global-nav-link" href="/"', spa_html)
        self.assertIn('class="global-nav-link active" href="/finance-status"', spa_html)
        self.assertIn('🖥️ | Patoli MotoHub', spa_html)
        self.assertIn('💰 | Finance Status Tracker', spa_html)

        # Mutating Finance API without X-CSRFToken fails with HTTP 400 JSON
        no_csrf_post = self.client.post("/api/v1/prompts", json={"title": "x", "promptText": "y"})
        self.assertEqual(no_csrf_post.status_code, 400)
        self.assertEqual(no_csrf_post.get_json(), {"error": "Invalid or missing CSRF token"})

        no_csrf_put = self.client.put("/api/v1/financial-status/1", json={"financialStatus": 100})
        self.assertEqual(no_csrf_put.status_code, 400)
        self.assertEqual(no_csrf_put.get_json(), {"error": "Invalid or missing CSRF token"})

        no_csrf_del = self.client.delete("/api/v1/prompts/1")
        self.assertEqual(no_csrf_del.status_code, 400)
        self.assertEqual(no_csrf_del.get_json(), {"error": "Invalid or missing CSRF token"})

        # Mutating Finance API with X-CSRFToken passes CSRF check (reaches DB layer -> 503)
        import modules.financial_status as fs

        with patch(
            "modules.prompts._get_ready_connection",
            side_effect=fs.DatabaseUnavailableError("no db"),
        ):
            with_csrf = self.client.post(
                "/api/v1/prompts",
                json={"title": "x", "promptText": "y"},
                headers={"X-CSRFToken": api_csrf},
            )
            self.assertNotEqual(with_csrf.status_code, 401)
            self.assertEqual(with_csrf.status_code, 503)

        # Logout invalidates session, returns to /, and re-locks Finance routes
        logout_resp = self.client.post(
            "/logout",
            data={"csrf_token": api_csrf},
            follow_redirects=False,
        )
        self.assertEqual(logout_resp.status_code, 302)
        self.assertTrue(logout_resp.headers["Location"].endswith("/"))

        self.assertEqual(self.client.get("/").status_code, 200)
        self.assertEqual(self.client.get("/finance-status").status_code, 302)
        self.assertEqual(self.client.get("/api/v1/prompts").status_code, 401)

    def test_bearer_token_auth_for_finance_apis_and_ui_isolation(self):
        import modules.financial_status as fs

        valid_headers = {"Authorization": "Bearer test-finance-bearer-token-12345"}

        # Valid Bearer token works across GET, POST, PUT, DELETE without cookie or X-CSRFToken
        with patch(
            "modules.prompts._get_ready_connection",
            side_effect=fs.DatabaseUnavailableError("no db"),
        ), patch(
            "modules.financial_status._get_ready_connection",
            side_effect=fs.DatabaseUnavailableError("no db"),
        ):
            for method, path, body in [
                ("GET", "/api/v1/prompts", None),
                ("POST", "/api/v1/prompts", {"title": "t", "promptText": "p"}),
                (
                    "PUT",
                    "/api/v1/financial-status/1",
                    {
                        "yearMonth": "2026-12",
                        "typeOfFund": "Savings",
                        "assetClassType": "Cash",
                        "financialStatus": 100,
                    },
                ),
                ("DELETE", "/api/v1/prompts/1", None),
            ]:
                kwargs = {"headers": valid_headers}
                if body is not None:
                    kwargs["json"] = body
                resp = getattr(self.client, method.lower())(path, **kwargs)
                self.assertEqual(resp.status_code, 503)

        # Invalid or malformed Bearer tokens return 401 JSON
        for bad_auth in ["Bearer wrong-token", "Basic dXNlcjpwYXNz", "Bearer "]:
            resp = self.client.post(
                "/api/v1/prompts",
                json={"title": "t", "promptText": "p"},
                headers={"Authorization": bad_auth},
            )
            self.assertEqual(resp.status_code, 401)
            self.assertEqual(resp.get_json(), {"error": "Authentication required"})

        # Empty FINANCE_API_TOKEN disables Bearer auth cleanly
        with patch.dict(os.environ, {"FINANCE_API_TOKEN": ""}):
            resp = self.client.get("/api/v1/prompts", headers={"Authorization": "Bearer "})
            self.assertEqual(resp.status_code, 401)

        # HTML UI route (/finance-status) does NOT accept Bearer tokens; still redirects to /login
        ui_resp = self.client.get("/finance-status", headers=valid_headers, follow_redirects=False)
        self.assertEqual(ui_resp.status_code, 302)
        self.assertIn("/login?next=/finance-status", ui_resp.headers["Location"])


if __name__ == "__main__":
    unittest.main()
