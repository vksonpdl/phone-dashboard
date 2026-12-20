import datetime
import os
import unittest
from unittest.mock import patch

from werkzeug.security import generate_password_hash

import app as main_app
import modules.gold_purchase as gp


class FakeGoldCursor:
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
        if q.startswith("SELECT scheme_id, store_location, scheme_code, start_date, updated_at FROM gold_scheme_summary"):
            self._one = self.conn.scheme
        elif q.startswith("INSERT INTO gold_scheme_summary"):
            s_id, s_loc, s_code, s_date = params
            now = datetime.datetime(2026, 12, 20, 7, 15, 0)
            self.conn.scheme = (s_id, s_loc, s_code, s_date, now)
            self._one = self.conn.scheme
        elif q.startswith("SELECT id, purchase_date, purchase_amount"):
            self._rows = sorted(self.conn.entries.values(), key=lambda r: (r[1], r[0]))
        elif q.startswith("INSERT INTO gold_purchase_entries"):
            p_date, p_amt, p_mode, g_rate, w_grams, p_status = params
            self.conn.next_id += 1
            now = datetime.datetime(2026, 12, 20, 7, 15, 0)
            row = (self.conn.next_id, p_date, p_amt, p_mode, g_rate, w_grams, p_status, now, now)
            self.conn.entries[self.conn.next_id] = row
            self._one = row
        elif q.startswith("UPDATE gold_purchase_entries"):
            p_date, p_amt, p_mode, g_rate, w_grams, p_status, eid = params
            if eid not in self.conn.entries:
                self._one = None
                return
            old = self.conn.entries[eid]
            now = datetime.datetime(2026, 12, 20, 7, 20, 0)
            row = (eid, p_date, p_amt, p_mode, g_rate, w_grams, p_status, old[7], now)
            self.conn.entries[eid] = row
            self._one = row
        elif q.startswith("DELETE FROM gold_purchase_entries"):
            eid = params[0]
            if eid not in self.conn.entries:
                self._one = None
                return
            del self.conn.entries[eid]
            self._one = (eid,)

    def fetchone(self):
        return self._one

    def fetchall(self):
        return list(self._rows)


class FakeTransaction:
    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False


class FakeGoldConn:
    def __init__(self):
        self.scheme = None
        self.next_id = 0
        self.entries = {}

    def cursor(self):
        return FakeGoldCursor(self)

    def transaction(self):
        return FakeTransaction()

    def commit(self):
        pass

    def close(self):
        pass


class TestGoldPurchaseApi(unittest.TestCase):
    def setUp(self):
        self.app = main_app.app
        self.app.config["TESTING"] = True
        self.client = self.app.test_client()
        self.conn = FakeGoldConn()
        self.env_patcher = patch.dict(
            os.environ,
            {
                "SECRET_KEY": "test-secret-key",
                "FINANCE_USER": "finance_admin",
                "FINANCE_PASS_HASH": generate_password_hash("s3cr3t-pass"),
                "FINANCE_API_TOKEN": "gold-bearer-token-123",
            },
        )
        self.env_patcher.start()

    def tearDown(self):
        self.env_patcher.stop()

    def test_unauthenticated_requests_return_401_json(self):
        for method, path in [
            ("GET", "/api/v1/gold-purchase/scheme"),
            ("PUT", "/api/v1/gold-purchase/scheme"),
            ("GET", "/api/v1/gold-purchase/entries"),
            ("POST", "/api/v1/gold-purchase/entries"),
            ("PUT", "/api/v1/gold-purchase/entries/1"),
            ("DELETE", "/api/v1/gold-purchase/entries/1"),
        ]:
            resp = getattr(self.client, method.lower())(path)
            self.assertEqual(resp.status_code, 401)
            self.assertEqual(resp.get_json(), {"error": "Authentication required"})

    def test_scheme_summary_and_entries_crud_with_bearer_auth(self):
        headers = {"Authorization": "Bearer gold-bearer-token-123"}
        with patch.object(gp, "_get_ready_connection", return_value=self.conn):
            # Initial empty scheme
            s0 = self.client.get("/api/v1/gold-purchase/scheme", headers=headers)
            self.assertEqual(s0.status_code, 200)
            self.assertEqual(s0.get_json()["schemeId"], "")

            # Save scheme summary
            s1 = self.client.put(
                "/api/v1/gold-purchase/scheme",
                headers=headers,
                json={
                    "schemeId": "GLD-2026-01",
                    "storeLocation": "Kochi MG Road",
                    "schemeCode": "SWARNA-11M",
                    "startDate": "2026-01-15",
                },
            )
            self.assertEqual(s1.status_code, 200)
            self.assertEqual(s1.get_json()["schemeId"], "GLD-2026-01")
            self.assertEqual(s1.get_json()["startDate"], "2026-01-15")

            # Create entry without weightGrams -> auto-calculated
            e1 = self.client.post(
                "/api/v1/gold-purchase/entries",
                headers=headers,
                json={
                    "purchaseDate": "2026-02-15",
                    "purchaseAmount": 14400,
                    "purchaseMode": "UPI-PhonePe",
                    "goldRate": 7200,
                    "paymentStatus": "Confirmed",
                },
            )
            self.assertEqual(e1.status_code, 201)
            self.assertEqual(e1.get_json()["weightGrams"], 2.0)

            # Client-supplied weightGrams is ignored; server computes round(5000 / 7500, 4) = 0.6667
            e2 = self.client.post(
                "/api/v1/gold-purchase/entries",
                headers=headers,
                json={
                    "purchaseDate": "2026-03-15",
                    "purchaseAmount": 5000,
                    "purchaseMode": "CREDIT CARD",
                    "goldRate": 7500,
                    "weightGrams": 99.99,
                    "paymentStatus": "Pending",
                },
            )
            self.assertEqual(e2.status_code, 201)
            self.assertEqual(e2.get_json()["weightGrams"], 0.6667)

            # List entries & totals
            lst = self.client.get("/api/v1/gold-purchase/entries", headers=headers)
            self.assertEqual(lst.status_code, 200)
            body = lst.get_json()
            self.assertEqual(body["totals"]["count"], 2)
            self.assertEqual(body["totals"]["totalAmount"], 19400.0)
            self.assertEqual(body["totals"]["totalWeightGrams"], 2.6667)

            # Update entry without weightGrams recalculates weight on server
            upd = self.client.put(
                "/api/v1/gold-purchase/entries/2",
                headers=headers,
                json={
                    "purchaseDate": "2026-03-15",
                    "purchaseAmount": 15000,
                    "purchaseMode": "UPI-Google Pay",
                    "goldRate": 7500,
                    "paymentStatus": "In-Progress",
                },
            )
            self.assertEqual(upd.status_code, 200)
            self.assertEqual(upd.get_json()["paymentStatus"], "In-Progress")
            self.assertEqual(upd.get_json()["weightGrams"], 2.0)

            # Validation rejects zero, negative, missing, and non-numeric amount/rate without division by zero
            invalid_cases = [
                {"purchaseAmount": 0, "goldRate": 7500},
                {"purchaseAmount": -500, "goldRate": 7500},
                {"purchaseAmount": 5000, "goldRate": 0},
                {"purchaseAmount": 5000, "goldRate": -7200},
                {"purchaseAmount": "abc", "goldRate": 7500},
                {"purchaseAmount": 5000, "goldRate": None},
            ]
            for bad_fields in invalid_cases:
                payload = {
                    "purchaseDate": "2026-04-01",
                    "purchaseMode": "UPI-PhonePe",
                    "paymentStatus": "Confirmed",
                    **bad_fields,
                }
                r_post = self.client.post("/api/v1/gold-purchase/entries", headers=headers, json=payload)
                self.assertEqual(r_post.status_code, 400)
                self.assertIn("error", r_post.get_json())
                r_put = self.client.put("/api/v1/gold-purchase/entries/1", headers=headers, json=payload)
                self.assertEqual(r_put.status_code, 400)
                self.assertIn("error", r_put.get_json())

            # Validation rejects invalid mode & status
            bad = self.client.post(
                "/api/v1/gold-purchase/entries",
                headers=headers,
                json={
                    "purchaseDate": "2026-04-01",
                    "purchaseAmount": 1000,
                    "purchaseMode": "BITCOIN",
                    "goldRate": 7000,
                    "paymentStatus": "Confirmed",
                },
            )
            self.assertEqual(bad.status_code, 400)

            # Delete entry & 404 on missing
            d1 = self.client.delete("/api/v1/gold-purchase/entries/2", headers=headers)
            self.assertEqual(d1.status_code, 200)
            d_missing = self.client.delete("/api/v1/gold-purchase/entries/999", headers=headers)
            self.assertEqual(d_missing.status_code, 404)

    def test_open_connection_helper_and_json_500_error_handler(self):
        import modules.financial_status as fs

        headers = {"Authorization": "Bearer gold-bearer-token-123"}
        # Verify real _get_ready_connection() uses fs._open_connection()
        gp._schema_initialized = False
        with patch.object(fs, "_open_connection", return_value=self.conn) as mock_open:
            resp = self.client.get("/api/v1/gold-purchase/scheme", headers=headers)
            self.assertEqual(resp.status_code, 200)
            mock_open.assert_called_once()

        # Verify unexpected exceptions return JSON 500 rather than HTML
        with patch.object(gp, "_get_ready_connection", side_effect=RuntimeError("boom")):
            err_resp = self.client.get("/api/v1/gold-purchase/entries", headers=headers)
            self.assertEqual(err_resp.status_code, 500)
            self.assertEqual(err_resp.get_json(), {"error": "Internal server error"})


if __name__ == "__main__":
    unittest.main()
