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


if __name__ == "__main__":
    unittest.main()
