import unittest
from app import app as flask_app
from modules.system_info import get_phone_ip, get_device

class TestSystemInfoPhoneIP(unittest.TestCase):
    def setUp(self):
        self.client = flask_app.test_client()

    def test_get_phone_ip_structure(self):
        ip_info = get_phone_ip()
        self.assertIn("ipv4", ip_info)
        self.assertIn("ipv6", ip_info)
        self.assertIsInstance(ip_info["ipv4"], str)
        self.assertIsInstance(ip_info["ipv6"], str)

    def test_get_device_includes_phone_ip(self):
        device = get_device()
        self.assertIn("phone_ip", device)
        self.assertIn("ipv4", device["phone_ip"])
        self.assertIn("ipv6", device["phone_ip"])
        self.assertIn("cpu_percent", device)

    def test_system_overview_endpoint(self):
        response = self.client.get("/api/v1/system")
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertIn("cpu", data)
        self.assertIn("percent", data["cpu"])
        self.assertIn("storage", data)
        self.assertFalse(any(v.get("name") == "System Data" for v in data["storage"]))
        self.assertIn("device", data)
        self.assertIn("phone_ip", data["device"])
        self.assertIn("ipv4", data["device"]["phone_ip"])
        self.assertIn("ipv6", data["device"]["phone_ip"])

    def test_system_overview_ui_has_internal_storage_and_cpu_cards(self):
        import os

        base = os.path.dirname(os.path.dirname(__file__))
        with open(os.path.join(base, "static", "index.html"), "r", encoding="utf-8") as f:
            html = f.read()

        self.assertIn("<h2>CPU Usage</h2>", html)
        self.assertIn('id="cpu-pct"', html)
        self.assertIn('id="cpu-bar"', html)
        self.assertIn("<h2>Internal Storage</h2>", html)
        self.assertIn('id="storage-pct"', html)
        self.assertIn('id="storage-bar"', html)
        self.assertIn('id="storage-used"', html)
        self.assertIn('id="storage-avail"', html)
        self.assertIn('id="storage-total"', html)
        self.assertNotIn("System Data", html)

if __name__ == "__main__":
    unittest.main()
