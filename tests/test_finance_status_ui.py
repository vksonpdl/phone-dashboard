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


if __name__ == "__main__":
    unittest.main()
