import unittest
from flask import Flask
import modules.finance_status_ui as ui
from modules.auth import init_auth


class TestFinanceStatusUI(unittest.TestCase):
    def setUp(self):
        self.app = Flask(__name__, static_folder="../static")
        self.app.config["LOGIN_DISABLED"] = True
        self.app.config["WTF_CSRF_ENABLED"] = False
        self.app.register_blueprint(ui.bp)
        init_auth(self.app)
        self.client = self.app.test_client()

    def test_finance_status_page_serves_spa(self):
        resp = self.client.get("/finance-status")
        self.assertEqual(resp.status_code, 200)
        html = resp.get_data(as_text=True)
        self.assertIn("Summary", html)
        self.assertNotIn("Index / Summary", html)
        self.assertIn("theme-toggle-btn", html)
        self.assertIn("🌙 Dark", html)
        self.assertIn('title="Toggle Dark/Light Mode"', html)
        self.assertIn("print-summary-btn", html)
        self.assertIn("print-updater-btn", html)
        self.assertIn("print-config-btn", html)
        self.assertIn("print-prompts-btn", html)
        self.assertLess(html.index("print-summary-btn"), html.index("refresh-summary-btn"))
        self.assertLess(html.index("print-updater-btn"), html.index("updater-refresh-btn"))
        self.assertLess(html.index("print-config-btn"), html.index("config-refresh-btn"))
        self.assertLess(html.index("print-prompts-btn"), html.index("prompts-refresh-btn"))
        self.assertIn("Finance Summary Updater", html)
        self.assertIn("Config Mapping", html)
        self.assertIn("Prompts", html)
        self.assertIn("tab-prompts", html)
        self.assertIn("prompts-add-form", html)
        self.assertIn("prompts-add-title", html)
        self.assertIn("prompts-add-text", html)
        self.assertIn("prompts-list", html)
        self.assertIn("Allowed Type of Fund - Asset Class / Type mapping", html)
        self.assertIn("updater-allowed-mappings", html)
        self.assertIn("config-add-form", html)
        self.assertIn("config-mappings-body", html)
        self.assertNotIn("Add Finance Summary", html)
        self.assertIn("updater-period-select", html)
        self.assertIn("updater-records-body", html)
        self.assertIn("updater-add-form", html)
        self.assertIn("updater-add-fund", html)
        self.assertIn("updater-add-asset", html)
        self.assertIn("updater-add-status", html)
        self.assertIn("updater-confirm-modal", html)
        self.assertIn("updater-confirm-btn", html)
        self.assertIn("updater-cancel-btn", html)
        self.assertIn("finance-status.js", html)
        self.assertIn("Fund Type Allocation", html)
        self.assertIn("Asset Class Type Allocation", html)
        self.assertIn("chart-allocation", html)
        self.assertIn("chart-asset-allocation", html)
        self.assertIn("chart-trend", html)
        self.assertIn("chart-range-select", html)
        self.assertIn("fund-summary-foot", html)
        self.assertIn("line-items-foot", html)
        self.assertIn('data-sort="current"', html)
        self.assertIn('data-sort="fund"', html)
        self.assertIn('data-sort="typeOfFund"', html)
        self.assertIn('data-sort="assetClassType"', html)
        self.assertLess(html.index("charts-row"), html.index("chart-asset-allocation"))
        self.assertLess(html.index("chart-asset-allocation"), html.index("chart-trend"))
        self.assertLess(html.index("chart-trend"), html.index("Fund-Type Progress"))

    def test_finance_status_theme_toggle_consistency(self):
        import os

        base = os.path.dirname(os.path.dirname(__file__))
        with open(os.path.join(base, "static", "finance-status.html"), "r", encoding="utf-8") as f:
            html = f.read()
        with open(os.path.join(base, "static", "finance-status.css"), "r", encoding="utf-8") as f:
            css = f.read()
        with open(os.path.join(base, "static", "finance-status.js"), "r", encoding="utf-8") as f:
            js = f.read()

        self.assertIn('id="theme-toggle-btn"', html)
        self.assertIn('title="Toggle Dark/Light Mode"', html)
        self.assertIn("🌙 Dark", html)
        self.assertIn(".theme-toggle-btn", css)
        self.assertIn("☀️ Light", js)
        self.assertIn("🌙 Dark", js)
        self.assertIn("motohub-theme", js)

    def test_gold_purchase_tab_position_and_controls(self):
        import os

        base = os.path.dirname(os.path.dirname(__file__))
        with open(os.path.join(base, "static", "finance-status.html"), "r", encoding="utf-8") as f:
            html = f.read()
        with open(os.path.join(base, "static", "finance-status.js"), "r", encoding="utf-8") as f:
            js = f.read()

        self.assertIn('data-tab="gold"', html)
        self.assertIn("Gold Purchase", html)
        self.assertLess(html.index('data-tab="summary"'), html.index('data-tab="gold"'))
        self.assertLess(html.index('data-tab="gold"'), html.index('data-tab="add"'))
        self.assertIn('id="gold-scheme-edit-btn"', html)
        self.assertIn('id="gold-scheme-save-btn"', html)
        self.assertIn('id="gold-scheme-cancel-btn"', html)
        self.assertIn('id="gold-open-add-modal-btn"', html)
        self.assertIn('id="gold-add-modal"', html)
        self.assertIn('id="gold-add-close-btn"', html)
        self.assertIn('id="gold-add-cancel-btn"', html)
        self.assertIn('id="gold-add-form"', html)
        self.assertNotIn('id="gold-add-weight"', html)
        self.assertIn('id="gold-add-weight-preview"', html)
        self.assertIn('id="gold-entries-body"', html)
        self.assertIn("UPI-PhonePe", html)
        self.assertIn("UPI-Google Pay", html)
        self.assertIn("In-Progress", html)
        self.assertIn("function clearBanner(", js)
        self.assertIn("if (!el) return;", js)
        self.assertIn("function setupModalDialog(", js)
        self.assertIn("syncAddWeightPreview", js)

    def test_creation_modals_for_updater_and_config(self):
        import os

        base = os.path.dirname(os.path.dirname(__file__))
        with open(os.path.join(base, "static", "finance-status.html"), "r", encoding="utf-8") as f:
            html = f.read()
        with open(os.path.join(base, "static", "finance-status.js"), "r", encoding="utf-8") as f:
            js = f.read()

        # Trigger buttons in tab action bars
        self.assertIn('id="updater-open-add-modal-btn"', html)
        self.assertIn('id="config-open-add-modal-btn"', html)

        # Modal containers, close/cancel buttons, and modal banners
        for modal_id, close_id, cancel_id, banner_id, form_id in [
            ("updater-add-modal", "updater-add-close-btn", "updater-add-cancel-btn", "updater-modal-banner", "updater-add-form"),
            ("config-add-modal", "config-add-close-btn", "config-add-cancel-btn", "config-modal-banner", "config-add-form"),
        ]:
            self.assertIn(f'id="{modal_id}"', html)
            self.assertIn(f'id="{close_id}"', html)
            self.assertIn(f'id="{cancel_id}"', html)
            self.assertIn(f'id="{banner_id}"', html)
            self.assertIn(f'id="{form_id}"', html)

        # Creation forms live inside the modals, not inline inside #tab-add / #tab-config
        tab_add_section = html[html.index('id="tab-add"'):html.index('id="tab-config"')]
        tab_config_section = html[html.index('id="tab-config"'):html.index('id="tab-prompts"')]
        self.assertNotIn('id="updater-add-form"', tab_add_section)
        self.assertNotIn('id="config-add-form"', tab_config_section)

        # Shared modal lifecycle wiring & banner reset
        self.assertIn("updaterModalCtrl = setupModalDialog(", js)
        self.assertIn("configModalCtrl = setupModalDialog(", js)
        self.assertIn("goldModalCtrl = setupModalDialog(", js)

    def test_prompts_creation_modal_and_controls(self):
        import os

        base = os.path.dirname(os.path.dirname(__file__))
        with open(os.path.join(base, "static", "finance-status.html"), "r", encoding="utf-8") as f:
            html = f.read()
        with open(os.path.join(base, "static", "finance-status.js"), "r", encoding="utf-8") as f:
            js = f.read()

        self.assertIn('id="prompts-open-add-modal-btn"', html)
        for el_id in [
            "prompts-add-modal",
            "prompts-add-close-btn",
            "prompts-add-cancel-btn",
            "prompts-modal-banner",
            "prompts-add-form",
        ]:
            self.assertIn(f'id="{el_id}"', html)

        tab_prompts_section = html[html.index('id="tab-prompts"'):html.index('id="prompts-add-modal"')]
        self.assertNotIn('id="prompts-add-form"', tab_prompts_section)
        self.assertIn("promptsModalCtrl = setupModalDialog(", js)

    def test_gold_purchase_dual_axis_chart_and_placement(self):
        import os

        base = os.path.dirname(os.path.dirname(__file__))
        with open(os.path.join(base, "static", "finance-status.html"), "r", encoding="utf-8") as f:
            html = f.read()
        with open(os.path.join(base, "static", "finance-status.js"), "r", encoding="utf-8") as f:
            js = f.read()

        # Chart card sits directly above Gold Purchase Details and below Scheme Summary
        self.assertIn('id="gold-chart-card"', html)
        self.assertIn('id="gold-chart-readout"', html)
        self.assertIn('id="gold-chart-body"', html)
        self.assertLess(html.index('class="card gold-scheme-card"'), html.index('id="gold-chart-card"'))
        self.assertLess(html.index('id="gold-chart-card"'), html.index("Gold Purchase Details"))

        # JS chart builder, dual-axis legend, tooltip, empty state, and live re-render hook
        self.assertIn("function buildGoldChartSeries(", js)
        self.assertIn("function renderGoldPurchaseChart(", js)
        self.assertIn("Purchase Amount (₹) — Left Axis", js)
        self.assertIn("Weight Purchased (g) — Right Axis", js)
        self.assertIn("gold-chart-tooltip", js)
        self.assertIn("No gold purchases recorded yet", js)
        self.assertIn("renderGoldPurchaseChart();", js)

    def test_vehicle_loan_tab_and_gold_modal_defaults(self):
        import os

        base = os.path.dirname(os.path.dirname(__file__))
        with open(os.path.join(base, "static", "finance-status.html"), "r", encoding="utf-8") as f:
            html = f.read()
        with open(os.path.join(base, "static", "finance-status.js"), "r", encoding="utf-8") as f:
            js = f.read()

        self.assertIn('data-tab="vehicle-loan"', html)
        self.assertIn('id="tab-vehicle-loan"', html)
        self.assertIn('id="vehicle-loan-edit-btn"', html)
        self.assertIn('id="vehicle-loan-modal"', html)
        for label in [
            "Borrower Name",
            "Loan Account No",
            "Vehicle Details",
            "Branch / IFSC",
            "Sanction Date",
            "Sanction Amount",
            "Interest Rate (p.a.)",
            "Loan Tenure",
            "Monthly EMI",
            "First Installment Date",
        ]:
            self.assertIn(label, html)

        tab_vl = html[html.index('id="tab-vehicle-loan"'):html.index('id="vehicle-loan-modal"')]
        modal_vl = html[html.index('id="vehicle-loan-modal"'):html.index('id="updater-add-modal"')]
        loan_summary_section = tab_vl[:tab_vl.index("Loan Payment History")]
        self.assertIn("card gold-scheme-card", loan_summary_section)
        self.assertIn("gold-scheme-grid", loan_summary_section)
        self.assertNotIn("<table", loan_summary_section)
        self.assertNotIn("Delete", loan_summary_section)
        self.assertNotIn("Delete", modal_vl)

        self.assertIn("/api/v1/finance/vehicle-loan", js)
        self.assertIn("vehicleLoanModalCtrl = setupModalDialog(", js)
        self.assertIn("function localTodayIsoDate(", js)
        self.assertIn('goldAddAmount.value = "12000"', js)

    def test_vehicle_loan_payments_modal_and_universal_table_sorting(self):
        import os

        base = os.path.dirname(os.path.dirname(__file__))
        with open(os.path.join(base, "static", "finance-status.html"), "r", encoding="utf-8") as f:
            html = f.read()
        with open(os.path.join(base, "static", "finance-status.js"), "r", encoding="utf-8") as f:
            js = f.read()

        # Add Loan Payment Details button sits immediately left of Refresh inside #tab-vehicle-loan
        self.assertIn('id="vehicle-loan-add-payment-btn"', html)
        self.assertLess(html.index('id="vehicle-loan-add-payment-btn"'), html.index('id="vehicle-loan-refresh-btn"'))
        self.assertLess(html.index('id="vehicle-loan-grid"'), html.index("Loan Payment History"))

        # Payment modal fields & status enum
        for el_id in [
            "vehicle-loan-payment-modal",
            "vl-pay-date",
            "vl-pay-emi",
            "vl-pay-interest",
            "vl-pay-principal",
            "vl-pay-status",
            "vl-pay-notes",
        ]:
            self.assertIn(f'id="{el_id}"', html)
        for st in ("Completed", "Pending", "Inprogress"):
            self.assertIn(f'value="{st}"', html)

        # Sortable headers across loanPayments, gold, and updater tables
        for tbl in ("loanPayments", "gold", "updater"):
            self.assertIn(f'data-table="{tbl}"', html)

        self.assertIn("/api/v1/finance/vehicle-loan/payments", js)
        self.assertIn('loanPayments: { col: "paymentDate", dir: "asc" }', js)
        self.assertIn("renderVehicleLoanPayments();", js)

    def test_vehicle_loan_completed_pending_summary_and_payment_crud(self):
        import os

        base = os.path.dirname(os.path.dirname(__file__))
        with open(os.path.join(base, "static", "finance-status.html"), "r", encoding="utf-8") as f:
            html = f.read()
        with open(os.path.join(base, "static", "finance-status.js"), "r", encoding="utf-8") as f:
            js = f.read()

        for el_id in [
            "vl-comp-principal",
            "vl-comp-interest",
            "vl-comp-total",
            "vl-comp-tx",
            "vl-pend-principal",
            "vl-pend-interest",
            "vl-pend-total",
            "vl-pend-tx",
            "vl-pend-warning",
        ]:
            self.assertIn(f'id="{el_id}"', html)

        self.assertIn("function extractLatestAnnualRate(", js)
        self.assertIn("function parseNumericValue(", js)
        self.assertIn("function computeVehicleLoanMetrics(", js)
        self.assertIn("function openEditVehicleLoanPaymentModal(", js)
        self.assertIn("/api/v1/finance/vehicle-loan/payments/${", js)

        self.assertIn('id="vehicle-loan-stored-section"', html)
        self.assertIn('class="loan-summary-divider"', html)
        self.assertIn('id="vehicle-loan-calculated-section"', html)
        stored_sec = html[html.index('id="vehicle-loan-stored-section"'):html.index('class="loan-summary-divider"')]
        calc_sec = html[html.index('id="vehicle-loan-calculated-section"'):html.index("Loan Payment History")]
        self.assertIn('id="vehicle-loan-edit-btn"', stored_sec)
        self.assertNotIn("Edit", calc_sec)
        self.assertNotIn("Delete", calc_sec)

    def test_vehicle_loan_print_labels_and_modal_order(self):
        import os

        static_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "static")
        with open(os.path.join(static_dir, "finance-status.html"), "r", encoding="utf-8") as f:
            html = f.read()
        with open(os.path.join(static_dir, "finance-status.css"), "r", encoding="utf-8") as f:
            css = f.read()
        with open(os.path.join(static_dir, "finance-status.js"), "r", encoding="utf-8") as f:
            js = f.read()

        # Print button sits directly to the left of Refresh
        print_idx = html.index('id="vehicle-loan-print-btn"')
        refresh_idx = html.index('id="vehicle-loan-refresh-btn"')
        add_btn_idx = html.index('id="vehicle-loan-add-payment-btn"')
        self.assertLess(add_btn_idx, print_idx)
        self.assertLess(print_idx, refresh_idx)
        self.assertIn("@media print", css)
        self.assertIn("window.print()", js)

        # Loan Summary Section 1 heading and unprefixed Completed / Pending labels
        stored_sec = html[html.index('id="vehicle-loan-stored-section"'):html.index('class="loan-summary-divider"')]
        self.assertIn("Loan Details", stored_sec)
        self.assertNotIn("Stored Loan Details", stored_sec)

        calc_sec = html[html.index('id="vehicle-loan-calculated-section"'):html.index("Loan Payment History")]
        for old_label in (
            "Completed Principal Payment",
            "Completed Interest Payment",
            "Completed Total",
            "Completed Transactions",
            "Pending Principal Payment",
            "Pending Interest Payment",
            "Pending Total",
            "Pending Transactions",
        ):
            self.assertNotIn(old_label, calc_sec)
        for clean_label in ("Principal Payment", "Interest Payment", "Total", "Transactions"):
            self.assertEqual(calc_sec.count(f">{clean_label}<"), 2)

        # Modal field order: EMI Amount -> Principal Payment -> Interest Payment
        modal_sec = html[html.index('id="vl-pay-form"'):html.index('id="vl-pay-save-btn"')]
        self.assertLess(modal_sec.index('id="vl-pay-emi"'), modal_sec.index('id="vl-pay-principal"'))
        self.assertLess(modal_sec.index('id="vl-pay-principal"'), modal_sec.index('id="vl-pay-interest"'))
        self.assertIn("computeVehicleLoanInterest", js)
        self.assertIn("function generateProjectedVehicleLoanPayments(", js)
        self.assertIn("function openInsertProjectedPaymentModal(", js)
        self.assertIn('insertBtn.textContent = "Insert"', js)

    def test_budget_planner_tab_and_summary_logic(self):
        import json
        import os
        import shutil
        import subprocess

        static_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "static")
        with open(os.path.join(static_dir, "finance-status.html"), "r", encoding="utf-8") as f:
            html = f.read()
        with open(os.path.join(static_dir, "finance-status.js"), "r", encoding="utf-8") as f:
            js = f.read()

        for marker in (
            'id="tab-btn-budget-planner"',
            'id="tab-budget-planner"',
            'id="bp-period-select"',
            'id="bp-clone-btn"',
            'id="bp-summary-table"',
            'id="bp-summary-foot"',
            'id="bp-detail-table"',
            'id="bp-modal"',
            'id="bp-in-category"',
            'id="bp-in-default"',
            'id="bp-in-total"',
            'id="bp-in-paid"',
            'id="bp-in-pending"',
            'id="bp-in-payment-type"',
            'id="bp-in-spend-type"',
            "Online Transaction",
            "Credit Card",
            "Investment",
            "Expense",
        ):
            self.assertIn(marker, html)

        # Clone Budget sits left of + Add Budget Item
        self.assertLess(html.index('id="bp-clone-btn"'), html.index('id="bp-add-btn"'))
        # Cash removed from Type of Payment dropdown
        bp_pay_select = html[html.index('id="bp-in-payment-type"'):html.index('id="bp-in-spend-type"')]
        self.assertNotIn("Cash", bp_pay_select)
        # Default column sits immediately right of Category
        bp_thead = html[html.index('id="bp-detail-table"'):html.index('id="bp-detail-body"')]
        self.assertIn('<h2 class="section-title">Detailed Plan</h2>', html)
        self.assertNotIn("Detailed Plan Table", html)
        self.assertLess(bp_thead.index("<th>#</th>"), bp_thead.index('data-sort="category"'))
        self.assertLess(bp_thead.index('data-sort="category"'), bp_thead.index('data-sort="isDefault"'))
        self.assertLess(bp_thead.index('data-sort="isDefault"'), bp_thead.index('data-sort="totalAmount"'))

        vl_thead = html[html.index('id="vehicle-loan-payments-table"'):html.index('id="vehicle-loan-payments-body"')]
        self.assertLess(vl_thead.index("<th>#</th>"), vl_thead.index('data-sort="paymentDate"'))

        self.assertIn("/api/v1/finance/budget-planner/clone", js)
        self.assertIn("bp-summary-total-row", js)

        node_bin = shutil.which("node")
        if node_bin:
            p_start = js.index("  function getBudgetPlannerPeriodOptions(")
            p_end = js.index("  function initBudgetPlannerPeriods()")
            s_start = js.index("  function computeBudgetSummaryRows(")
            s_end = js.index("  function createPendingBadgeCell(")
            harness = (
                js[p_start:p_end]
                + js[s_start:s_end]
                + """
const periods = getBudgetPlannerPeriodOptions(new Date(2026, 11, 15));
const summary = computeBudgetSummaryRows([
  { paymentType: "Cash", totalAmount: 1000, paidAmount: 400, pendingAmount: 600 },
  { paymentType: "Cash", totalAmount: 500, paidAmount: 500, pendingAmount: 0 },
  { paymentType: "Credit Card", totalAmount: 2000, paidAmount: 2000, pendingAmount: 0 },
]);
console.log(JSON.stringify({ periods, summary }));
"""
            )
            proc = subprocess.run([node_bin, "-e", harness], capture_output=True, text=True, check=True)
            out = json.loads(proc.stdout)
            self.assertEqual(
                out["periods"],
                [
                    {"value": "2026-12", "label": "December 2026"},
                    {"value": "2027-01", "label": "January 2027"},
                ],
            )
            cash_row = next(r for r in out["summary"] if r["paymentType"] == "Cash")
            self.assertEqual(cash_row["totalAmount"], 1500)
            self.assertEqual(cash_row["paidAmount"], 900)
            self.assertEqual(cash_row["pendingAmount"], 600)

            # Verify th.sortable dispatch for bpSummary and bpDetail
            self.assertIn('tbl === "bpSummary"', js)
            self.assertIn('tbl === "bpDetail"', js)

            # Verify sortRows handles numeric, currency-string, boolean, and case-insensitive text
            sort_start = js.index("  function sortRows(rows, sortCfg) {")
            sort_end = js.index("  function updateSortIndicators() {")
            parse_start = js.index("  function parseNumericValue(val) {")
            parse_end = js.index("  function extractLatestAnnualRate(")
            sort_harness = (
                js[parse_start:parse_end]
                + js[sort_start:sort_end]
                + """
const items = [
  { category: "zeta", isDefault: true, totalAmount: "₹2,000.00" },
  { category: "Alpha", isDefault: false, totalAmount: "₹10,000.00" },
  { category: "beta", isDefault: true, totalAmount: "₹500.00" }
];
console.log(JSON.stringify({
  byCatAsc: sortRows(items, { col: "category", dir: "asc" }).map(x => x.category),
  byTotalAsc: sortRows(items, { col: "totalAmount", dir: "asc" }).map(x => x.category),
  byDefDesc: sortRows(items, { col: "isDefault", dir: "desc" }).map(x => x.isDefault),
}));
"""
            )
            s_proc = subprocess.run([node_bin, "-e", sort_harness], capture_output=True, text=True, check=True)
            s_out = json.loads(s_proc.stdout)
            self.assertEqual(s_out["byCatAsc"], ["Alpha", "beta", "zeta"])
            self.assertEqual(s_out["byTotalAsc"], ["beta", "zeta", "Alpha"])
            self.assertEqual(s_out["byDefDesc"], [True, True, False])


if __name__ == "__main__":
    unittest.main()
