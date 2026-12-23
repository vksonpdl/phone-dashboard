import datetime
import os
import unittest
from unittest.mock import patch

from werkzeug.security import generate_password_hash

import app as main_app
import modules.vehicle_loan as vl


class FakeVehicleLoanCursor:
    def __init__(self, conn):
        self.conn = conn
        self._one = None
        self._rows = []

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def execute(self, query, params=None):
        q = " ".join(query.split())
        if (
            q.startswith("CREATE TABLE IF NOT EXISTS vehicle_loan_details")
            or q.startswith("CREATE TABLE IF NOT EXISTS vehicle_loan_payments")
            or q.startswith("ALTER TABLE vehicle_loan_details")
        ):
            return
        if q.startswith("SELECT borrower_name, loan_account_no"):
            self._one = self.conn.row
        elif q.startswith("INSERT INTO vehicle_loan_details"):
            (
                b_name,
                acc_no,
                veh,
                branch,
                s_date,
                s_amt,
                rate,
                tenure,
                emi,
                f_date,
            ) = params
            now = datetime.datetime(2026, 12, 22, 14, 30, 0)
            self.conn.row = (
                b_name,
                acc_no,
                veh,
                branch,
                s_date,
                s_amt,
                rate,
                tenure,
                emi,
                f_date,
                now,
            )
            self._one = self.conn.row
        elif q.startswith("SELECT id, payment_date, emi_amount"):
            self._rows = sorted(self.conn.payments, key=lambda r: (r[1], r[0]))
        elif q.startswith("INSERT INTO vehicle_loan_payments"):
            p_date, emi, interest, principal, status, notes = params
            self.conn.next_payment_id += 1
            now = datetime.datetime(2026, 12, 22, 19, 30, 0)
            row = (
                self.conn.next_payment_id,
                p_date,
                emi,
                interest,
                principal,
                status,
                notes,
                now,
                now,
            )
            self.conn.payments.append(row)
            self._one = row
        elif q.startswith("UPDATE vehicle_loan_payments"):
            p_date, emi, interest, principal, status, notes, pid = params
            for idx, existing in enumerate(self.conn.payments):
                if existing[0] == pid:
                    updated_row = (
                        pid,
                        p_date,
                        emi,
                        interest,
                        principal,
                        status,
                        notes,
                        existing[7],
                        datetime.datetime(2026, 12, 22, 19, 45, 0),
                    )
                    self.conn.payments[idx] = updated_row
                    self._one = updated_row
                    return
            self._one = None
        elif q.startswith("DELETE FROM vehicle_loan_payments"):
            pid = params[0]
            for idx, existing in enumerate(self.conn.payments):
                if existing[0] == pid:
                    self.conn.payments.pop(idx)
                    self._one = (pid,)
                    return
            self._one = None

    def fetchone(self):
        return self._one

    def fetchall(self):
        return self._rows


class FakeTx:
    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False


class FakeVehicleLoanConn:
    def __init__(self):
        self.row = None
        self.next_payment_id = 0
        self.payments = []

    def cursor(self):
        return FakeVehicleLoanCursor(self)

    def transaction(self):
        return FakeTx()

    def commit(self):
        pass

    def close(self):
        pass


class TestVehicleLoanApi(unittest.TestCase):
    def setUp(self):
        self.app = main_app.app
        self.app.config["TESTING"] = True
        self.client = self.app.test_client()
        self.conn = FakeVehicleLoanConn()
        self.env_patcher = patch.dict(
            os.environ,
            {
                "SECRET_KEY": "test-secret-key",
                "FINANCE_USER": "finance_admin",
                "FINANCE_PASS_HASH": generate_password_hash("s3cr3t-pass"),
                "FINANCE_API_TOKEN": "vehicle-loan-token-123",
            },
        )
        self.env_patcher.start()

    def tearDown(self):
        self.env_patcher.stop()

    def test_unauthenticated_returns_401_and_delete_not_allowed(self):
        for method in ("get", "put", "post"):
            resp = getattr(self.client, method)("/api/v1/finance/vehicle-loan")
            self.assertEqual(resp.status_code, 401)
            self.assertEqual(resp.get_json(), {"error": "Authentication required"})

        headers = {"Authorization": "Bearer vehicle-loan-token-123"}
        del_resp = self.client.delete("/api/v1/finance/vehicle-loan", headers=headers)
        self.assertEqual(del_resp.status_code, 405)

    def test_vehicle_loan_encrypts_sensitive_fields_and_returns_decrypted_json(self):
        headers = {"Authorization": "Bearer vehicle-loan-token-123"}
        payload = {
            "borrowerName": "Vijayakumar S",
            "loanAccountNo": "VL-9876543210",
            "vehicleDetails": "Tata Nexon EV",
            "branchIfsc": "Kochi MG Road / HDFC0000123",
            "sanctionDate": "2026-01-10",
            "sanctionAmount": 1200000,
            "interestRate": 8.75,
            "loanTenure": "60 Months",
            "monthlyEmi": 24765.5,
            "firstInstallmentDate": "2026-02-10",
        }

        with patch.object(vl, "_get_ready_connection", return_value=self.conn):
            # Initial empty GET
            g0 = self.client.get("/api/v1/finance/vehicle-loan", headers=headers)
            self.assertEqual(g0.status_code, 200)
            self.assertEqual(g0.get_json()["borrowerName"], "")

            # PUT saves encrypted sensitive fields and returns decrypted JSON
            p1 = self.client.put("/api/v1/finance/vehicle-loan", headers=headers, json=payload)
            self.assertEqual(p1.status_code, 200)
            data = p1.get_json()
            self.assertEqual(data["borrowerName"], "Vijayakumar S")
            self.assertEqual(data["loanAccountNo"], "VL-9876543210")
            self.assertEqual(data["branchIfsc"], "Kochi MG Road / HDFC0000123")
            self.assertEqual(data["sanctionAmount"], 1200000.0)
            self.assertEqual(data["monthlyEmi"], 24765.5)
            self.assertEqual(data["interestRate"], 8.75)

            # Stored DB columns are Fernet ciphertext (gAAAAA...)
            for idx in (0, 1, 3, 5, 8):
                self.assertTrue(str(self.conn.row[idx]).startswith("gAAAAA"))

            # Subsequent GET decrypts properly
            g1 = self.client.get("/api/v1/finance/vehicle-loan", headers=headers)
            self.assertEqual(g1.status_code, 200)
            self.assertEqual(g1.get_json()["borrowerName"], "Vijayakumar S")
            self.assertEqual(g1.get_json()["monthlyEmi"], 24765.5)

            # Corrupted/plaintext data in DB triggers 500 JSON (never returns plaintext)
            self.conn.row = (
                "Plaintext Borrower",
                self.conn.row[1],
                self.conn.row[2],
                self.conn.row[3],
                self.conn.row[4],
                self.conn.row[5],
                self.conn.row[6],
                self.conn.row[7],
                self.conn.row[8],
                self.conn.row[9],
                self.conn.row[10],
            )
            bad = self.client.get("/api/v1/finance/vehicle-loan", headers=headers)
            self.assertEqual(bad.status_code, 500)
            self.assertNotIn("Plaintext Borrower", str(bad.get_json()))

    def test_vehicle_loan_payments_auth_encryption_and_validation(self):
        for method in ("get", "post"):
            resp = getattr(self.client, method)("/api/v1/finance/vehicle-loan/payments")
            self.assertEqual(resp.status_code, 401)
            self.assertEqual(resp.get_json(), {"error": "Authentication required"})

        headers = {"Authorization": "Bearer vehicle-loan-token-123"}
        with patch.object(vl, "_get_ready_connection", return_value=self.conn):
            # Validation rejects invalid status or negative emiAmount
            bad_status = self.client.post(
                "/api/v1/finance/vehicle-loan/payments",
                headers=headers,
                json={
                    "paymentDate": "2026-12-22",
                    "emiAmount": 24765.5,
                    "interestPayment": 8500,
                    "principalPayment": 16265.5,
                    "status": "Invalid",
                },
            )
            self.assertEqual(bad_status.status_code, 400)

            # Create two payments (later date first, earlier date second -> GET sorts ascending)
            p1 = self.client.post(
                "/api/v1/finance/vehicle-loan/payments",
                headers=headers,
                json={
                    "paymentDate": "2026-03-10",
                    "emiAmount": 24765.5,
                    "interestPayment": 8400.0,
                    "principalPayment": 16365.5,
                    "status": "Inprogress",
                    "notes": "March installment",
                },
            )
            self.assertEqual(p1.status_code, 201)
            self.assertEqual(p1.get_json()["emiAmount"], 24765.5)
            self.assertEqual(p1.get_json()["notes"], "March installment")

            p2 = self.client.post(
                "/api/v1/finance/vehicle-loan/payments",
                headers=headers,
                json={
                    "paymentDate": "2026-02-10",
                    "emiAmount": 24765.5,
                    "interestPayment": 8500.0,
                    "principalPayment": 16265.5,
                    "status": "Completed",
                    "notes": "Feb installment",
                },
            )
            self.assertEqual(p2.status_code, 201)

            # Verify Fernet ciphertext stored in DB for emi_amount, interest_payment, principal_payment, notes
            for row in self.conn.payments:
                for col_idx in (2, 3, 4, 6):
                    self.assertTrue(str(row[col_idx]).startswith("gAAAAA"))

            # Verify GET returns ascending by paymentDate
            lst = self.client.get("/api/v1/finance/vehicle-loan/payments", headers=headers)
            self.assertEqual(lst.status_code, 200)
            items = lst.get_json()["items"]
            self.assertEqual([i["paymentDate"] for i in items], ["2026-02-10", "2026-03-10"])
            self.assertEqual(items[0]["status"], "Completed")
            self.assertEqual(items[1]["status"], "Inprogress")

            # Tampered/plaintext field returns 500 JSON
            r0 = list(self.conn.payments[0])
            r0[2] = "24765.5"
            self.conn.payments[0] = tuple(r0)
            err = self.client.get("/api/v1/finance/vehicle-loan/payments", headers=headers)
            self.assertEqual(err.status_code, 500)

    def test_vehicle_loan_payment_put_delete_and_comma_separated_rates(self):
        # Auth enforcement on PUT & DELETE /payments/<id>
        self.assertEqual(self.client.put("/api/v1/finance/vehicle-loan/payments/1", json={}).status_code, 401)
        self.assertEqual(self.client.delete("/api/v1/finance/vehicle-loan/payments/1").status_code, 401)

        headers = {"Authorization": "Bearer vehicle-loan-token-123"}
        with patch.object(vl, "_get_ready_connection", return_value=self.conn):
            # Comma-separated interestRate persists cleanly
            loan_resp = self.client.put(
                "/api/v1/finance/vehicle-loan",
                headers=headers,
                json={
                    "borrowerName": "Vijayakumar S",
                    "loanAccountNo": "VL-101",
                    "vehicleDetails": "Nexon EV",
                    "branchIfsc": "Kochi / HDFC0000123",
                    "sanctionDate": "2026-01-10",
                    "sanctionAmount": 1200000,
                    "interestRate": "8.5%, 8.75, 9.0%",
                    "loanTenure": "60 Months",
                    "monthlyEmi": 24765.5,
                    "firstInstallmentDate": "2026-02-10",
                },
            )
            self.assertEqual(loan_resp.status_code, 200)
            self.assertEqual(loan_resp.get_json()["interestRate"], "8.5, 8.75, 9.0")

            # Create -> Update -> Delete payment row
            created = self.client.post(
                "/api/v1/finance/vehicle-loan/payments",
                headers=headers,
                json={
                    "paymentDate": "2026-02-10",
                    "emiAmount": 24765.5,
                    "interestPayment": 8500.0,
                    "principalPayment": 16265.5,
                    "status": "Pending",
                    "notes": "Initial",
                },
            )
            self.assertEqual(created.status_code, 201)
            pid = created.get_json()["id"]

            updated = self.client.put(
                f"/api/v1/finance/vehicle-loan/payments/{pid}",
                headers=headers,
                json={
                    "paymentDate": "2026-02-11",
                    "emiAmount": 24765.5,
                    "interestPayment": 8450.0,
                    "principalPayment": 16315.5,
                    "status": "Completed",
                    "notes": "Cleared",
                },
            )
            self.assertEqual(updated.status_code, 200)
            self.assertEqual(updated.get_json()["status"], "Completed")
            self.assertEqual(updated.get_json()["notes"], "Cleared")
            self.assertTrue(str(self.conn.payments[0][2]).startswith("gAAAAA"))
            self.assertTrue(str(self.conn.payments[0][6]).startswith("gAAAAA"))

            self.assertEqual(
                self.client.put(
                    "/api/v1/finance/vehicle-loan/payments/9999",
                    headers=headers,
                    json={
                        "paymentDate": "2026-02-11",
                        "emiAmount": 24765.5,
                        "interestPayment": 8450.0,
                        "principalPayment": 16315.5,
                        "status": "Completed",
                    },
                ).status_code,
                404,
            )

            deleted = self.client.delete(f"/api/v1/finance/vehicle-loan/payments/{pid}", headers=headers)
            self.assertEqual(deleted.status_code, 200)
            self.assertEqual(deleted.get_json(), {"deleted": True, "id": pid})
            self.assertEqual(self.client.delete(f"/api/v1/finance/vehicle-loan/payments/{pid}", headers=headers).status_code, 404)

    def test_vehicle_loan_pending_calculation_js(self):
        import json
        import shutil
        import subprocess

        node_bin = shutil.which("node")
        if not node_bin:
            self.skipTest("node is required to execute frontend JS calculation tests")

        js_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "static", "finance-status.js")
        with open(js_path, "r", encoding="utf-8") as f:
            js_src = f.read()

        start = js_src.index("  function parseNumericValue(val) {")
        end = js_src.index("  function renderVehicleLoanSummaryMetrics() {")
        snippet = js_src[start:end]

        c_start = js_src.index("  function computeVehicleLoanInterest(emiVal, principalVal) {")
        c_end = js_src.index("  function autoComputeVehicleLoanInterest() {")
        interest_snippet = js_src[c_start:c_end]

        harness = (
            "function fmtCurrency(v) { return Number(v).toFixed(2); }\n"
            + snippet
            + interest_snippet
            + """
const results = {
  parsedCurrency: parseNumericValue("₹8,50,000"),
  parsedPct: parseNumericValue("9.10%"),
  parsedInvalid: Number.isNaN(parseNumericValue("9.10abc")),
  latestRate: extractLatestAnnualRate("8.5%, 8.75, 9.10%"),
  zeroPending: computeVehicleLoanMetrics(
    { sanctionAmount: "₹1,00,000", monthlyEmi: "10,000", interestRate: "9%" },
    [{ status: "Completed", principalPayment: "1,00,000", interestPayment: "5,000" }]
  ),
  subPaisaTolerance: computeVehicleLoanMetrics(
    { sanctionAmount: 10000.004, monthlyEmi: 1000, interestRate: "12%" },
    [{ status: "Completed", principalPayment: 10000, interestPayment: 100 }]
  ),
  normalAmort: computeVehicleLoanMetrics(
    { sanctionAmount: "₹8,50,000", monthlyEmi: "18,500", interestRate: "8.5%, 9.10%" },
    [
      { status: "Completed", principalPayment: "₹50,000", interestPayment: "₹10,000" },
      { status: "Pending", principalPayment: "15,000", interestPayment: "5,000" }
    ]
  ),
  nonConverging: computeVehicleLoanMetrics(
    { sanctionAmount: 1000000, monthlyEmi: 5000, interestRate: "12%" },
    []
  ),
  autoInterestNormal: computeVehicleLoanInterest("24765.50", "16365.50"),
  autoInterestClamped: computeVehicleLoanInterest("20000", "25000"),
  autoInterestInvalid: computeVehicleLoanInterest("", "10000"),
  lastEmiRolloverAndPrepayExcluded: computeVehicleLoanMetrics(
    { sanctionAmount: 30000, monthlyEmi: 10000, interestRate: "12%", firstInstallmentDate: "2026-01-10" },
    [
      { status: "Completed", paymentDate: "2026-12-14", principalPayment: 5000, interestPayment: 300 },
      { status: "Completed", paymentDate: "2027-01-05", principalPayment: 5000, interestPayment: null },
      { status: "Completed", paymentDate: "2027-01-06", principalPayment: 0, interestPayment: 0 },
      { status: "Pending", paymentDate: "2027-02-10", principalPayment: 10000, interestPayment: 200 }
    ]
  ),
  lastEmiFallback: computeVehicleLoanMetrics(
    { sanctionAmount: 20000, monthlyEmi: 10500, interestRate: "12%", firstInstallmentDate: "2026-01-10" },
    []
  ),
  futureSchedule: generateProjectedVehicleLoanPayments(
    { sanctionAmount: 25000, monthlyEmi: 11746, interestRate: "12%", firstInstallmentDate: "2026-01-10" },
    [
      { status: "Completed", paymentDate: "2026-12-10", principalPayment: 5000, interestPayment: 200 },
      { status: "Completed", paymentDate: "2027-01-05", principalPayment: 0, interestPayment: 0 }
    ]
  ),
  futureScheduleZero: generateProjectedVehicleLoanPayments(
    { sanctionAmount: 10000, monthlyEmi: 5000, interestRate: "12%", firstInstallmentDate: "2026-01-10" },
    [{ status: "Completed", paymentDate: "2026-02-10", principalPayment: 10000, interestPayment: 100 }]
  ),
};
console.log(JSON.stringify(results));
"""
        )

        proc = subprocess.run([node_bin, "-e", harness], capture_output=True, text=True, check=True)
        out = json.loads(proc.stdout)

        self.assertEqual(out["parsedCurrency"], 850000)
        self.assertEqual(out["parsedPct"], 9.1)
        self.assertTrue(out["parsedInvalid"])
        self.assertEqual(out["latestRate"], 9.1)

        zp = out["zeroPending"]
        self.assertEqual(zp["pendingPrincipal"], 0)
        self.assertEqual(zp["pendingInterest"], 0)
        self.assertEqual(zp["pendingTotal"], 0)
        self.assertEqual(zp["pendingTx"], 0)

        # Sub-paisa remainder (0.004 <= 0.005) should produce 0 pending installments & 0 interest
        sp = out["subPaisaTolerance"]
        self.assertEqual(sp["pendingTx"], 0)
        self.assertEqual(sp["pendingInterest"], 0)

        na = out["normalAmort"]
        self.assertEqual(na["completedPrincipal"], 50000)
        self.assertEqual(na["pendingPrincipal"], 800000)
        # pendingInterest must be rounded to 2 decimal places and pendingTotal == pendingPrincipal + pendingInterest
        self.assertEqual(na["pendingInterest"], round(na["pendingInterest"], 2))
        self.assertEqual(na["pendingTotal"], round(na["pendingPrincipal"] + na["pendingInterest"], 2))
        self.assertGreater(na["pendingTx"], 0)
        self.assertIsNone(na["warning"])

        nc = out["nonConverging"]
        self.assertIsNone(nc["pendingInterest"])
        self.assertIsNone(nc["pendingTotal"])
        self.assertIsNone(nc["pendingTx"])
        self.assertIsNotNone(nc["warning"])

        self.assertEqual(out["autoInterestNormal"], "8400.00")
        self.assertEqual(out["autoInterestClamped"], "0.00")
        self.assertIsNone(out["autoInterestInvalid"])

        self.assertIsNone(zp["pendingLastEmiDate"])
        ler = out["lastEmiRolloverAndPrepayExcluded"]
        # Remaining 20,000 at 12% p.a. with 10,000 EMI takes 3 installments; anchor 2026-12 + 3 -> 2027-03-10
        self.assertEqual(ler["pendingTx"], 3)
        self.assertEqual(ler["pendingLastEmiDate"], "2027-03-10")

        lef = out["lastEmiFallback"]
        # Anchor fallback: 2026-01 - 1 month = 2025-12; + 2 installments -> 2026-02-10
        self.assertEqual(lef["pendingTx"], 2)
        self.assertEqual(lef["pendingLastEmiDate"], "2026-02-10")

        fs = out["futureSchedule"]
        # Remaining 20,000 at 12% p.a. with 11,746 EMI -> 2 installments:
        # Row 0: 2027-01-10, interest=200.00, principal=11546.00, emi=11746.00, isFirstProjected=True
        # Row 1: 2027-02-10, remaining=8454.00, interest=84.54, principal=8454.00, emi=8538.54, isFirstProjected=False
        self.assertEqual(len(fs), 2)
        self.assertEqual(fs[0]["paymentDate"], "2027-01-10")
        self.assertEqual(fs[0]["emiAmount"], 11746.0)
        self.assertEqual(fs[0]["interestPayment"], 200.0)
        self.assertEqual(fs[0]["principalPayment"], 11546.0)
        self.assertEqual(fs[0]["status"], "Pending")
        self.assertEqual(fs[0]["notes"], "Future Payment")
        self.assertTrue(fs[0]["isProjected"])
        self.assertTrue(fs[0]["isFirstProjected"])

        self.assertEqual(fs[1]["paymentDate"], "2027-02-10")
        self.assertEqual(fs[1]["interestPayment"], 84.54)
        self.assertEqual(fs[1]["principalPayment"], 8454.0)
        self.assertEqual(fs[1]["emiAmount"], 8538.54)
        self.assertFalse(fs[1]["isFirstProjected"])

        self.assertEqual(out["futureScheduleZero"], [])


if __name__ == "__main__":
    unittest.main()
