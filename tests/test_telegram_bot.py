import importlib
import os
import sys
import types
import unittest
from unittest.mock import MagicMock, patch
from flask import Flask


class TestTelegramBotToggle(unittest.TestCase):
    def _import_fresh_module(self, env_overrides, fake_telebot=None):
        sys.modules.pop("modules.telegram_bot", None)
        if fake_telebot is not None:
            sys.modules["telebot"] = fake_telebot
            sys.modules["telebot.types"] = fake_telebot.types
        else:
            sys.modules.pop("telebot", None)
            sys.modules.pop("telebot.types", None)

        with patch.dict(os.environ, env_overrides, clear=True):
            return importlib.import_module("modules.telegram_bot")

    def test_disabled_flag_skips_credentials_and_polling(self):
        for val in ("false", "False", "FALSE", "0", "no", "off"):
            mod = self._import_fresh_module({"TELGRAM_BOT_ENABLE": val})
            self.assertFalse(mod.is_bot_enabled())
            self.assertFalse(mod._bot_started)
            self.assertIsNone(mod.bot)

            app = Flask(__name__)
            app.register_blueprint(mod.bp)
            client = app.test_client()
            with patch.dict(os.environ, {"TELGRAM_BOT_ENABLE": val}, clear=True):
                resp = client.get("/api/v1/telegram/status")
            self.assertEqual(resp.status_code, 200)
            self.assertEqual(resp.get_json(), {"running": False, "enabled": False})

    def test_unset_or_empty_defaults_to_enabled_and_starts_bot(self):
        fake_telebot = types.ModuleType("telebot")
        fake_types = types.ModuleType("telebot.types")
        fake_bot = MagicMock()
        fake_bot.message_handler.return_value = lambda fn: fn
        fake_telebot.TeleBot = MagicMock(return_value=fake_bot)
        fake_telebot.types = fake_types

        for env in (
            {
                "BOT_TOKEN": "token",
                "ALLOWED_USER_ID": "12345",
                "DOWNLOAD_DIR": "/tmp",
                "TRANSMISSION_REMOTE": "transmission-remote",
            },
            {
                "TELGRAM_BOT_ENABLE": "",
                "BOT_TOKEN": "token",
                "ALLOWED_USER_ID": "12345",
                "DOWNLOAD_DIR": "/tmp",
                "TRANSMISSION_REMOTE": "transmission-remote",
            },
        ):
            with patch("threading.Thread") as mock_thread:
                mod = self._import_fresh_module(env, fake_telebot=fake_telebot)
                self.assertTrue(mod.is_bot_enabled())
                self.assertTrue(mod._bot_started)
                mock_thread.return_value.start.assert_called_once()

            app = Flask(__name__)
            app.register_blueprint(mod.bp)
            client = app.test_client()
            with patch.dict(os.environ, env, clear=True):
                resp = client.get("/api/v1/telegram/status")
            self.assertEqual(resp.status_code, 200)
            self.assertEqual(resp.get_json(), {"running": True, "enabled": True})

    def test_invalid_flag_value_raises_runtime_error(self):
        with self.assertRaises(RuntimeError):
            self._import_fresh_module({"TELGRAM_BOT_ENABLE": "maybe"})

    def test_format_device_info_includes_dashboard_urls(self):
        mod = self._import_fresh_module({"TELGRAM_BOT_ENABLE": "false"})
        with (
            patch.object(mod, "get_battery", return_value={"level": "85", "status": "Discharging", "temp_c": 31.2, "voltage_v": 4.1, "health": "Good"}),
            patch.object(mod, "get_storage", return_value=[]),
            patch.object(mod, "get_ram", return_value={"total_gb": 8, "used_gb": 4, "avail_gb": 4, "percent": 50}),
            patch.object(mod, "get_device", return_value={
                "model": "Pixel",
                "manufacturer": "Google",
                "android_version": "14",
                "kernel": "6.1",
                "uptime": "1h 5m",
                "phone_ip": {"ipv4": "192.168.1.42", "ipv6": "N/A"},
                "cpu_percent": 37.5,
            }),
        ):
            msg = mod.format_device_info()
        self.assertIn("37.5%", msg)
        self.assertIn("Device Monitor: http://192.168.1.42:8080", msg)
        self.assertIn("Finance Status Tracker: http://192.168.1.42:8080/finance-status", msg)

    def test_format_device_info_fallback_when_ipv4_unavailable(self):
        mod = self._import_fresh_module({"TELGRAM_BOT_ENABLE": "false"})
        with (
            patch.object(mod, "get_battery", return_value={"level": "85", "status": "Discharging", "temp_c": 31.2, "voltage_v": 4.1, "health": "Good"}),
            patch.object(mod, "get_storage", return_value=[]),
            patch.object(mod, "get_ram", return_value={"total_gb": 8, "used_gb": 4, "avail_gb": 4, "percent": 50}),
            patch.object(mod, "get_device", return_value={
                "model": "Pixel",
                "manufacturer": "Google",
                "android_version": "14",
                "kernel": "6.1",
                "uptime": "1h 5m",
                "phone_ip": {"ipv4": "N/A", "ipv6": "N/A"},
            }),
        ):
            msg = mod.format_device_info()
        self.assertNotIn("http://N/A:8080", msg)
        self.assertIn("Unavailable (no active IPv4 address)", msg)

    def test_send_startup_device_info_enabled_disabled_and_error_resilience(self):
        from unittest.mock import MagicMock

        mod = self._import_fresh_module({"TELGRAM_BOT_ENABLE": "false"})
        fake_bot = MagicMock()
        mod.bot = fake_bot
        mod.ALLOWED_USER_ID = 12345

        # Disabled when TELGRAM_BOT_ENABLE=false
        with patch.dict(os.environ, {"TELGRAM_BOT_ENABLE": "false"}):
            self.assertFalse(mod.send_startup_device_info())
        fake_bot.send_message.assert_not_called()

        # Enabled sends startup + Device Info including CPU
        with patch.dict(os.environ, {"TELGRAM_BOT_ENABLE": "true"}), patch.object(
            mod, "format_device_info", return_value="📱 *Device Status & Info*\n• Usage: `42.0%`"
        ):
            self.assertTrue(mod.send_startup_device_info())
        fake_bot.send_message.assert_called_once()
        sent_text = fake_bot.send_message.call_args[0][1]
        self.assertIn("Application Started", sent_text)
        self.assertIn("42.0%", sent_text)

        # Telegram failure is logged gracefully without raising
        fake_bot.send_message.side_effect = RuntimeError("Telegram unreachable")
        with patch.dict(os.environ, {"TELGRAM_BOT_ENABLE": "true"}), patch.object(
            mod, "format_device_info", return_value="info"
        ), self.assertLogs(mod.__name__, level="ERROR"):
            self.assertFalse(mod.send_startup_device_info())

    def test_handle_db_backup_sends_document_and_cleans_up(self):
        import tempfile
        mod = self._import_fresh_module({"TELGRAM_BOT_ENABLE": "false"})
        mod.ALLOWED_USER_ID = 12345
        mod.bot = MagicMock()
        mod.types = MagicMock()

        tmp_dir = tempfile.mkdtemp(prefix="test_tg_bak_")
        zip_path = os.path.join(tmp_dir, "2026-12-18-10-42-05.zip")
        with open(zip_path, "wb") as fh:
            fh.write(b"PK\x05\x06" + b"\x00" * 18)

        msg = MagicMock()
        msg.from_user.id = 12345
        msg.chat.id = 999

        with patch.object(
            mod,
            "create_database_backup_zip",
            return_value={"temp_dir": tmp_dir, "zip_path": zip_path, "zip_name": "2026-12-18-10-42-05.zip"},
        ):
            mod.handle_db_backup(msg)

        mod.bot.send_document.assert_called_once()
        self.assertFalse(os.path.exists(tmp_dir))

    def test_handle_db_backup_reports_error_gracefully(self):
        mod = self._import_fresh_module({"TELGRAM_BOT_ENABLE": "false"})
        mod.ALLOWED_USER_ID = 12345
        mod.bot = MagicMock()
        mod.types = MagicMock()

        msg = MagicMock()
        msg.from_user.id = 12345
        msg.chat.id = 999

        with patch.object(mod, "create_database_backup_zip", side_effect=RuntimeError("pg_dump missing")):
            mod.handle_db_backup(msg)

        mod.bot.send_document.assert_not_called()
        sent_texts = [call.args[1] for call in mod.bot.send_message.call_args_list]
        self.assertTrue(any("DB Backup failed" in t and "pg_dump missing" in t for t in sent_texts))

    def test_cloudflared_removed_from_menu_and_handlers(self):
        mod = self._import_fresh_module({"TELGRAM_BOT_ENABLE": "false"})
        mod.types = MagicMock()
        mod.types.KeyboardButton.side_effect = lambda label: label

        mod.main_menu_keyboard()
        button_labels = [call.args[0] for call in mod.types.KeyboardButton.call_args_list]
        self.assertNotIn("Start cloudflared", button_labels)
        self.assertNotIn("Stop cloudflared", button_labels)
        self.assertFalse(hasattr(mod, "handle_start_cloudflared"))
        self.assertFalse(hasattr(mod, "handle_stop_cloudflared"))


if __name__ == "__main__":
    unittest.main()
