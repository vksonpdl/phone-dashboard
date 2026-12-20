import datetime
import unittest
from unittest.mock import patch
from flask import Flask

import modules.financial_status as fs
from modules.auth import init_auth


class FakeUniqueViolation(Exception):
    sqlstate = "23505"


class FakeCursor:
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
        self.conn.executed.append((q, params))

        if q.startswith("SELECT id, name FROM type_of_fund"):
            self._rows = [(i + 1, name) for i, name in enumerate(fs.TYPE_OF_FUND_SEEDS)]
        elif q.startswith("SELECT id, name FROM asset_class_type"):
            self._rows = [(i + 1, name) for i, name in enumerate(fs.ASSET_CLASS_TYPE_SEEDS)]
        elif q.startswith("SELECT name FROM type_of_fund"):
            self._rows = [(name,) for name in fs.TYPE_OF_FUND_SEEDS]
        elif q.startswith("SELECT name FROM asset_class_type WHERE is_active = TRUE"):
            self._rows = [(name,) for name in fs.ASSET_CLASS_TYPE_SEEDS if name not in self.conn.inactive_assets]
        elif q.startswith("SELECT name FROM asset_class_type"):
            self._rows = [(name,) for name in fs.ASSET_CLASS_TYPE_SEEDS]
        elif q.startswith("SELECT tof.name, act.name FROM fund_asset_mapping"):
            self._rows = list(self.conn.mappings)
        elif q.startswith("SELECT fam.id, tof.name, act.name, act.id, act.is_active FROM fund_asset_mapping"):
            include_inactive = "WHERE act.is_active = TRUE" not in q
            rows = []
            for idx, (fund_name, asset_name) in enumerate(self.conn.mappings, start=1):
                is_active = asset_name not in self.conn.inactive_assets
                if include_inactive or is_active:
                    asset_id = (
                        fs.ASSET_CLASS_TYPE_SEEDS.index(asset_name) + 1
                        if asset_name in fs.ASSET_CLASS_TYPE_SEEDS
                        else 100
                    )
                    rows.append((idx, fund_name, asset_name, asset_id, is_active))
            self._rows = rows
        elif q.startswith("INSERT INTO asset_class_type"):
            if self.conn.raise_unique_on_asset:
                raise FakeUniqueViolation("duplicate asset class")
            self.conn.next_asset_id += 1
            self._one = (self.conn.next_asset_id,)
        elif q.startswith("INSERT INTO fund_asset_mapping"):
            self.conn.next_map_id += 1
            self._one = (self.conn.next_map_id,)
        elif q.startswith("UPDATE asset_class_type SET is_active"):
            is_active, asset_id = params
            if asset_id < 1 or asset_id > len(fs.ASSET_CLASS_TYPE_SEEDS):
                self._one = None
            else:
                name = fs.ASSET_CLASS_TYPE_SEEDS[asset_id - 1]
                if is_active:
                    self.conn.inactive_assets.discard(name)
                else:
                    self.conn.inactive_assets.add(name)
                self._one = (asset_id, name, is_active)
        elif q.startswith("INSERT INTO financial_status"):
            if self.conn.raise_unique_on_insert:
                raise FakeUniqueViolation("duplicate key value violates unique constraint")
            self.conn.next_id += 1
            now = datetime.datetime(2026, 12, 17, 10, 30, 0)
            self._one = (self.conn.next_id, now, now)
        elif q.startswith("SELECT fs.id, fs.year_month") and "WHERE fs.id = %s" in q:
            self._one = self.conn.single_row
        elif q.startswith("SELECT fs.id, fs.year_month"):
            self._rows = list(self.conn.list_rows)
        elif q.startswith("UPDATE financial_status"):
            if self.conn.raise_unique_on_update:
                raise FakeUniqueViolation("duplicate key value violates unique constraint")
            if self.conn.single_row is None:
                self._one = None
            else:
                created = datetime.datetime(2026, 12, 1, 9, 0, 0)
                updated = datetime.datetime(2026, 12, 17, 12, 0, 0)
                self._one = (params[4], created, updated)
        elif q.startswith("DELETE FROM financial_status"):
            if self.conn.single_row is None:
                self._one = None
            else:
                self._one = (params[0],)

    def fetchall(self):
        return self._rows

    def fetchone(self):
        return self._one


class FakeTransaction:
    def __init__(self, conn):
        self.conn = conn

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        if exc_type is not None:
            self.conn.rolled_back = True
        else:
            self.conn.committed = True
        return False


class FakeConnection:
    def __init__(self):
        self.executed = []
        self.next_id = 0
        self.committed = False
        self.rolled_back = False
        self.closed = False
        self.raise_unique_on_insert = False
        self.raise_unique_on_update = False
        self.raise_unique_on_asset = False
        self.next_asset_id = len(fs.ASSET_CLASS_TYPE_SEEDS)
        self.next_map_id = len(fs.FUND_ASSET_MAPPING_SEEDS)
        self.inactive_assets = set()
        self.mappings = list(fs.FUND_ASSET_MAPPING_SEEDS)
        self.single_row = None
        self.list_rows = []

    def cursor(self):
        return FakeCursor(self)

    def transaction(self):
        return FakeTransaction(self)

    def commit(self):
        self.committed = True

    def close(self):
        self.closed = True


class TestFinancialStatusAPI(unittest.TestCase):
    def setUp(self):
        self.app = Flask(__name__)
        self.app.config["LOGIN_DISABLED"] = True
        self.app.config["WTF_CSRF_ENABLED"] = False
        self.app.register_blueprint(fs.bp)
        init_auth(self.app)
        self.client = self.app.test_client()
        self.conn = FakeConnection()

    def test_post_batch_success_positive_zero_negative(self):
        payload = [
            {
                "yearMonth": "2026-12",
                "typeOfFund": "Savings",
                "assetClassType": "HDFC",
                "financialStatus": 150000,
            },
            {
                "yearMonth": "2026-12",
                "typeOfFund": "Emergency Fund",
                "assetClassType": "SBI",
                "financialStatus": 0,
            },
            {
                "yearMonth": "2026-12",
                "typeOfFund": "Debt",
                "assetClassType": "Credit Card",
                "financialStatus": -50000,
            },
        ]
        with patch.object(fs, "_get_ready_connection", return_value=self.conn):
            resp = self.client.post("/api/v1/financial-status", json=payload)

        self.assertEqual(resp.status_code, 201)
        data = resp.get_json()
        self.assertEqual(len(data["items"]), 3)
        self.assertEqual(data["items"][2]["financialStatus"], -50000)
        self.assertTrue(self.conn.committed)
        self.assertTrue(self.conn.closed)

    def test_post_rejects_empty_list_and_non_list(self):
        resp_empty = self.client.post("/api/v1/financial-status", json=[])
        self.assertEqual(resp_empty.status_code, 400)

        resp_obj = self.client.post(
            "/api/v1/financial-status",
            json={
                "yearMonth": "2026-12",
                "typeOfFund": "Savings",
                "assetClassType": "HDFC",
                "financialStatus": 100,
            },
        )
        self.assertEqual(resp_obj.status_code, 400)

    def test_post_rejects_invalid_fields(self):
        bad_month = [
            {
                "yearMonth": "2026-13",
                "typeOfFund": "Savings",
                "assetClassType": "HDFC",
                "financialStatus": 100,
            }
        ]
        self.assertEqual(self.client.post("/api/v1/financial-status", json=bad_month).status_code, 400)

        bad_amount = [
            {
                "yearMonth": "2026-12",
                "typeOfFund": "Savings",
                "assetClassType": "HDFC",
                "financialStatus": True,
            }
        ]
        self.assertEqual(self.client.post("/api/v1/financial-status", json=bad_amount).status_code, 400)

        bad_lookup = [
            {
                "yearMonth": "2026-12",
                "typeOfFund": "Fixed",
                "assetClassType": "HDFC",
                "financialStatus": 100,
            }
        ]
        with patch.object(fs, "_get_ready_connection", return_value=self.conn):
            self.assertEqual(self.client.post("/api/v1/financial-status", json=bad_lookup).status_code, 400)

    def test_post_rejects_in_batch_duplicate_and_db_conflict_with_rollback(self):
        dup_batch = [
            {
                "yearMonth": "2026-12",
                "typeOfFund": "Savings",
                "assetClassType": "HDFC",
                "financialStatus": 100,
            },
            {
                "yearMonth": "2026-12",
                "typeOfFund": "Savings",
                "assetClassType": "HDFC",
                "financialStatus": 200,
            },
        ]
        self.assertEqual(self.client.post("/api/v1/financial-status", json=dup_batch).status_code, 409)

        self.conn.raise_unique_on_insert = True
        payload = [dup_batch[0]]
        with patch.object(fs, "_get_ready_connection", return_value=self.conn):
            resp = self.client.post("/api/v1/financial-status", json=payload)
        self.assertEqual(resp.status_code, 409)
        self.assertTrue(self.conn.rolled_back)

    def test_get_list_and_single_and_lookups(self):
        now = datetime.datetime(2026, 12, 17, 10, 30, 0)
        self.conn.list_rows = [(1, "2026-12", "Savings", "HDFC", 150000, now, now)]
        self.conn.single_row = (1, "2026-12", "Savings", "HDFC", 150000, now, now)

        with patch.object(fs, "_get_ready_connection", return_value=self.conn):
            list_resp = self.client.get("/api/v1/financial-status?yearMonth=2026-12")
            self.assertEqual(list_resp.status_code, 200)
            self.assertEqual(len(list_resp.get_json()["items"]), 1)

            get_resp = self.client.get("/api/v1/financial-status/1")
            self.assertEqual(get_resp.status_code, 200)
            self.assertEqual(get_resp.get_json()["assetClassType"], "HDFC")

            lookups_resp = self.client.get("/api/v1/financial-status/lookups")
            self.assertEqual(lookups_resp.status_code, 200)
            self.assertEqual(len(lookups_resp.get_json()["typeOfFund"]), 6)
            self.assertIn("Retirement Fund", lookups_resp.get_json()["typeOfFund"])
            self.assertNotIn("Fixed", lookups_resp.get_json()["typeOfFund"])
            self.assertEqual(len(lookups_resp.get_json()["assetClassType"]), 12)

        self.conn.single_row = None
        with patch.object(fs, "_get_ready_connection", return_value=self.conn):
            self.assertEqual(self.client.get("/api/v1/financial-status/999").status_code, 404)

    def test_put_and_delete(self):
        now = datetime.datetime(2026, 12, 1, 9, 0, 0)
        self.conn.single_row = (1, "2026-12", "Savings", "HDFC", 150000, now, now)
        update_payload = {
            "yearMonth": "2026-12",
            "typeOfFund": "Savings",
            "assetClassType": "HDFC",
            "financialStatus": 165000,
        }
        with patch.object(fs, "_get_ready_connection", return_value=self.conn):
            put_resp = self.client.put("/api/v1/financial-status/1", json=update_payload)
            self.assertEqual(put_resp.status_code, 200)
            self.assertEqual(put_resp.get_json()["financialStatus"], 165000)

            del_resp = self.client.delete("/api/v1/financial-status/1")
            self.assertEqual(del_resp.status_code, 200)
            self.assertTrue(del_resp.get_json()["deleted"])

        self.conn.single_row = None
        with patch.object(fs, "_get_ready_connection", return_value=self.conn):
            self.assertEqual(self.client.put("/api/v1/financial-status/999", json=update_payload).status_code, 404)
            self.assertEqual(self.client.delete("/api/v1/financial-status/999").status_code, 404)

    def test_database_unavailable_returns_503(self):
        with patch.object(
            fs,
            "_get_ready_connection",
            side_effect=fs.DatabaseUnavailableError("DB not configured"),
        ):
            resp = self.client.get("/api/v1/financial-status")
        self.assertEqual(resp.status_code, 503)
        self.assertIn("error", resp.get_json())

    def test_retirement_fund_type_supported_in_post_and_put(self):
        now = datetime.datetime(2026, 12, 17, 12, 0, 0)
        self.conn.single_row = (10, "2026-12", "Retirement Fund", "NPS", 409807, now, now)
        post_payload = [
            {
                "yearMonth": "2026-12",
                "typeOfFund": "Retirement Fund",
                "assetClassType": "NPS",
                "financialStatus": 409807,
            }
        ]
        put_payload = {
            "yearMonth": "2026-12",
            "typeOfFund": "Retirement Fund",
            "assetClassType": "NPS",
            "financialStatus": 420000,
        }
        with patch.object(fs, "_get_ready_connection", return_value=self.conn):
            post_resp = self.client.post("/api/v1/financial-status", json=post_payload)
            self.assertEqual(post_resp.status_code, 201)
            self.assertEqual(post_resp.get_json()["items"][0]["typeOfFund"], "Retirement Fund")

            put_resp = self.client.put("/api/v1/financial-status/10", json=put_payload)
            self.assertEqual(put_resp.status_code, 200)
            self.assertEqual(put_resp.get_json()["typeOfFund"], "Retirement Fund")
            self.assertEqual(put_resp.get_json()["financialStatus"], 420000)

    def test_mapping_seeds_and_post_validation(self):
        self.assertEqual(len(fs.FUND_ASSET_MAPPING_SEEDS), 16)
        with patch.object(fs, "_get_ready_connection", return_value=self.conn):
            resp = self.client.get("/api/v1/financial-status/mappings")
            self.assertEqual(resp.status_code, 200)
            self.assertEqual(len(resp.get_json()["mappings"]), 16)

            bad_mapping = [
                {
                    "yearMonth": "2026-12",
                    "typeOfFund": "Savings",
                    "assetClassType": "Credit Card",
                    "financialStatus": 1000,
                }
            ]
            bad_resp = self.client.post("/api/v1/financial-status", json=bad_mapping)
            self.assertEqual(bad_resp.status_code, 400)
            self.assertIn("Invalid mapping", bad_resp.get_json()["error"])

            self.conn.inactive_assets.add("HDFC")
            inactive_payload = [
                {
                    "yearMonth": "2026-12",
                    "typeOfFund": "Savings",
                    "assetClassType": "HDFC",
                    "financialStatus": 5000,
                }
            ]
            inact_resp = self.client.post("/api/v1/financial-status", json=inactive_payload)
            self.assertEqual(inact_resp.status_code, 400)
            self.assertIn("inactive", inact_resp.get_json()["error"].lower())

    def test_config_mapping_create_and_soft_delete_reactivate(self):
        with patch.object(fs, "_get_ready_connection", return_value=self.conn):
            create_resp = self.client.post(
                "/api/v1/financial-status/mappings",
                json={"assetClassType": "SGB", "typeOfFunds": ["Investment", "Retirement Fund"]},
            )
            self.assertEqual(create_resp.status_code, 201)
            self.assertEqual(len(create_resp.get_json()["mappings"]), 2)

            soft_del_resp = self.client.patch(
                "/api/v1/financial-status/asset-classes/3/status",
                json={"isActive": False},
            )
            self.assertEqual(soft_del_resp.status_code, 200)
            self.assertFalse(soft_del_resp.get_json()["isActive"])

            active_resp = self.client.get("/api/v1/financial-status/mappings")
            self.assertTrue(all(m["assetClassType"] != "HDFC" for m in active_resp.get_json()["mappings"]))

            all_resp = self.client.get("/api/v1/financial-status/mappings?includeInactive=true")
            hdfc_rows = [m for m in all_resp.get_json()["mappings"] if m["assetClassType"] == "HDFC"]
            self.assertTrue(len(hdfc_rows) > 0 and not hdfc_rows[0]["isActive"])

            react_resp = self.client.patch(
                "/api/v1/financial-status/asset-classes/3/status",
                json={"isActive": True},
            )
            self.assertEqual(react_resp.status_code, 200)
            self.assertTrue(react_resp.get_json()["isActive"])

            missing_resp = self.client.patch(
                "/api/v1/financial-status/asset-classes/999/status",
                json={"isActive": False},
            )
            self.assertEqual(missing_resp.status_code, 404)


if __name__ == "__main__":
    unittest.main()
