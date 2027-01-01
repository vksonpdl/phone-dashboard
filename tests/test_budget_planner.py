import datetime
import os
import unittest
from unittest.mock import patch

from werkzeug.security import generate_password_hash

os.environ.setdefault("FINANCE_USER", "admin")
os.environ.setdefault("FINANCE_PASS_HASH", generate_password_hash("secret123"))
os.environ.setdefault("SECRET_KEY", "test-secret-key")
os.environ["FINANCE_API_TOKEN"] = "budget-planner-token-123"

from app import app  # noqa: E402
import modules.budget_planner as bp  # noqa: E402


class FakeCursor:
    def __init__(self, conn):
        self.conn = conn
        self._one = None
        self._all = []

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def execute(self, sql, params=None):
        s = " ".join(sql.split())
        self._one = None
        self._all = []
        if (s.startswith("CREATE TABLE") or s.startswith("CREATE INDEX") or s.startswith("ALTER TABLE")):
            return
        if "SELECT category FROM budget_planner_items" in s:
            period = params[0]
            self._all = [(r[2],) for r in self.conn.items if r[1] == period]
            return
        if "FROM budget_planner_items" in s and s.startswith("SELECT"):
            period = params[0]
            self._all = [r for r in self.conn.items if r[1] == period]
            return
        if s.startswith("INSERT INTO budget_planner_items"):
            self.conn.next_id += 1
            now = datetime.datetime(2027, 1, 1, tzinfo=datetime.timezone.utc)
            row = (
                self.conn.next_id,
                params[0],
                params[1],
                params[2],
                params[3],
                params[4],
                params[5],
                params[6],
                params[7],
                now,
                now,
            )
            self.conn.items.append(row)
            self._one = row
            return
        if s.startswith("UPDATE budget_planner_items"):
            item_id = params[8]
            now = datetime.datetime(2027, 1, 1, tzinfo=datetime.timezone.utc)
            for idx, r in enumerate(self.conn.items):
                if r[0] == item_id:
                    updated = (
                        item_id,
                        params[0],
                        params[1],
                        params[2],
                        params[3],
                        params[4],
                        params[5],
                        params[6],
                        params[7],
                        r[9],
                        now,
                    )
                    self.conn.items[idx] = updated
                    self._one = updated
                    return
            self._one = None
            return
        if s.startswith("DELETE FROM budget_planner_items"):
            item_id = params[0]
            for idx, r in enumerate(self.conn.items):
                if r[0] == item_id:
                    self.conn.items.pop(idx)
                    self._one = (item_id,)
                    return
            self._one = None

    def fetchone(self):
        return self._one

    def fetchall(self):
        return list(self._all)


class FakeConnection:
    def __init__(self):
        self.items = []
        self.next_id = 0

    def cursor(self):
        return FakeCursor(self)

    def commit(self):
        pass

    def rollback(self):
        pass

    def close(self):
        pass


class TestBudgetPlannerApi(unittest.TestCase):
    def setUp(self):
        app.config["TESTING"] = True
        self.client = app.test_client()
        self.conn = FakeConnection()
        os.environ["FINANCE_API_TOKEN"] = "budget-planner-token-123"
        bp._schema_initialized = True

    def test_auth_enforced_on_all_budget_planner_endpoints(self):
        self.assertEqual(self.client.get("/api/v1/finance/budget-planner?period=2026-12").status_code, 401)
        self.assertEqual(self.client.post("/api/v1/finance/budget-planner", json={}).status_code, 401)
        self.assertEqual(self.client.put("/api/v1/finance/budget-planner/1", json={}).status_code, 401)
        self.assertEqual(self.client.delete("/api/v1/finance/budget-planner/1").status_code, 401)
        self.assertEqual(self.client.post("/api/v1/finance/budget-planner/clone", json={}).status_code, 401)

    def test_validation_encryption_and_crud_lifecycle(self):
        headers = {"Authorization": "Bearer budget-planner-token-123"}
        with patch.object(bp, "_get_ready_connection", return_value=self.conn):
            # Validation errors (including Cash removed)
            self.assertEqual(
                self.client.get("/api/v1/finance/budget-planner?period=bad", headers=headers).status_code,
                400,
            )
            self.assertEqual(
                self.client.post(
                    "/api/v1/finance/budget-planner",
                    headers=headers,
                    json={
                        "plannerPeriod": "2026-12",
                        "category": "Rent",
                        "totalAmount": 10000,
                        "paidAmount": 2000,
                        "paymentType": "Cash",
                        "spendType": "Expense",
                    },
                ).status_code,
                400,
            )
            self.assertEqual(
                self.client.post(
                    "/api/v1/finance/budget-planner",
                    headers=headers,
                    json={
                        "plannerPeriod": "2026-12",
                        "category": "Rent",
                        "totalAmount": -5,
                        "paidAmount": 0,
                        "paymentType": "Credit Card",
                        "spendType": "Expense",
                    },
                ).status_code,
                400,
            )

            # Create item -> verifies Fernet encryption + isDefault + server-computed pendingAmount
            created = self.client.post(
                "/api/v1/finance/budget-planner",
                headers=headers,
                json={
                    "plannerPeriod": "2026-12",
                    "category": "Home Rent",
                    "isDefault": True,
                    "totalAmount": 25000,
                    "paidAmount": 10000,
                    "paymentType": "Online Transaction",
                    "spendType": "Expense",
                },
            )
            self.assertEqual(created.status_code, 201)
            body = created.get_json()
            self.assertEqual(body["category"], "Home Rent")
            self.assertTrue(body["isDefault"])
            self.assertEqual(body["pendingAmount"], 15000.0)
            self.assertEqual(body["paymentType"], "Online Transaction")
            self.assertEqual(body["spendType"], "Expense")

            for col_idx in (2, 3, 4, 5, 6, 7, 8):
                self.assertTrue(str(self.conn.items[0][col_idx]).startswith("gAAAAA"))

            # Legacy row with NULL is_default deserializes cleanly as False
            legacy_row = list(self.conn.items[0])
            legacy_row[8] = None
            self.assertFalse(bp._serialize_item(tuple(legacy_row))["isDefault"])

            # Pre-populate 2027-01 with "  home rent " duplicate + add another source item in 2026-12
            self.client.post(
                "/api/v1/finance/budget-planner",
                headers=headers,
                json={
                    "plannerPeriod": "2027-01",
                    "category": "  home rent ",
                    "totalAmount": 30000,
                    "paidAmount": 5000,
                    "paymentType": "Credit Card",
                    "spendType": "Expense",
                },
            )
            self.client.post(
                "/api/v1/finance/budget-planner",
                headers=headers,
                json={
                    "plannerPeriod": "2026-12",
                    "category": "Insurance",
                    "isDefault": True,
                    "totalAmount": 12000,
                    "paidAmount": 12000,
                    "paymentType": "Credit Card",
                    "spendType": "Expense",
                },
            )
            self.client.post(
                "/api/v1/finance/budget-planner",
                headers=headers,
                json={
                    "plannerPeriod": "2026-12",
                    "category": "SIP Mutual Fund",
                    "isDefault": False,
                    "totalAmount": 15000,
                    "paidAmount": 15000,
                    "paymentType": "Online Transaction",
                    "spendType": "Investment",
                },
            )

            # Clone 2026-12 -> 2027-01 skips "Home Rent" (case-insensitive), keeps Total for Default=True, sets Total=0 for Default=False
            cloned = self.client.post(
                "/api/v1/finance/budget-planner/clone",
                headers=headers,
                json={"sourcePeriod": "2026-12"},
            )
            self.assertEqual(cloned.status_code, 200)
            self.assertEqual(
                cloned.get_json(),
                {"sourcePeriod": "2026-12", "targetPeriod": "2027-01", "clonedCount": 2, "skippedCount": 1},
            )

            jan_items = self.client.get("/api/v1/finance/budget-planner?period=2027-01", headers=headers).get_json()["items"]
            self.assertEqual(len(jan_items), 3)
            # Existing Home Rent untouched (total 30000, paid 5000)
            self.assertEqual(jan_items[0]["totalAmount"], 30000.0)
            self.assertEqual(jan_items[0]["paidAmount"], 5000.0)
            # Cloned Default=True Insurance keeps total=12000, paid=0, pending=12000
            self.assertEqual(jan_items[1]["category"], "Insurance")
            self.assertTrue(jan_items[1]["isDefault"])
            self.assertEqual(jan_items[1]["totalAmount"], 12000.0)
            self.assertEqual(jan_items[1]["paidAmount"], 0.0)
            self.assertEqual(jan_items[1]["pendingAmount"], 12000.0)
            # Cloned Default=False SIP Mutual Fund resets total=0, paid=0, pending=0
            self.assertEqual(jan_items[2]["category"], "SIP Mutual Fund")
            self.assertFalse(jan_items[2]["isDefault"])
            self.assertEqual(jan_items[2]["totalAmount"], 0.0)
            self.assertEqual(jan_items[2]["paidAmount"], 0.0)
            self.assertEqual(jan_items[2]["pendingAmount"], 0.0)

            # List scoped to period
            lst = self.client.get("/api/v1/finance/budget-planner?period=2026-12", headers=headers)
            self.assertEqual(lst.status_code, 200)
            self.assertEqual(len(lst.get_json()["items"]), 3)

            # Update item
            item_id = body["id"]
            upd = self.client.put(
                f"/api/v1/finance/budget-planner/{item_id}",
                headers=headers,
                json={
                    "plannerPeriod": "2026-12",
                    "category": "Home Rent",
                    "isDefault": False,
                    "totalAmount": 25000,
                    "paidAmount": 25000,
                    "paymentType": "Online Transaction",
                    "spendType": "Expense",
                },
            )
            self.assertEqual(upd.status_code, 200)
            self.assertEqual(upd.get_json()["pendingAmount"], 0.0)
            self.assertFalse(upd.get_json()["isDefault"])

            # Delete item
            d = self.client.delete(f"/api/v1/finance/budget-planner/{item_id}", headers=headers)
            self.assertEqual(d.status_code, 200)
            self.assertEqual(d.get_json(), {"deleted": True, "id": item_id})
            self.assertEqual(
                self.client.delete(f"/api/v1/finance/budget-planner/{item_id}", headers=headers).status_code,
                404,
            )


if __name__ == "__main__":
    unittest.main()
