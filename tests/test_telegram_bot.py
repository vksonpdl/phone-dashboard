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
                resp = client.get("/api/telegram/status")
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
                resp = client.get("/api/telegram/status")
            self.assertEqual(resp.status_code, 200)
            self.assertEqual(resp.get_json(), {"running": True, "enabled": True})

    def test_invalid_flag_value_raises_runtime_error(self):
        with self.assertRaises(RuntimeError):
            self._import_fresh_module({"TELGRAM_BOT_ENABLE": "maybe"})


if __name__ == "__main__":
    unittest.main()
