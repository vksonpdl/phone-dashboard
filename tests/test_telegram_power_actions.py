import os
import time
import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from telebot import types as telebot_types

import modules.system_monitor as system_monitor
import modules.telegram_bot as telegram_bot


class TestTelegramPowerActions(unittest.TestCase):
    def setUp(self):
        telegram_bot._pending_power_confirmations.clear()
        self.orig_allowed = telegram_bot.ALLOWED_USER_ID
        self.orig_types = telegram_bot.types
        telegram_bot.ALLOWED_USER_ID = 12345
        telegram_bot.types = telebot_types
        self.env_patcher = patch.dict(os.environ, {"TELEGRAM_CHAT_ID": "12345"})
        self.env_patcher.start()

    def tearDown(self):
        self.env_patcher.stop()
        telegram_bot.ALLOWED_USER_ID = self.orig_allowed
        telegram_bot.types = self.orig_types
        telegram_bot._pending_power_confirmations.clear()

    def _msg(self, user_id=12345, chat_id=12345, text="Device Shut Down"):
        return SimpleNamespace(
            chat=SimpleNamespace(id=chat_id),
            from_user=SimpleNamespace(id=user_id),
            text=text,
        )

    def _call(self, data, user_id=12345, chat_id=12345):
        return SimpleNamespace(
            id="cb-1",
            data=data,
            from_user=SimpleNamespace(id=user_id),
            message=SimpleNamespace(chat=SimpleNamespace(id=chat_id)),
        )

    def test_shutdown_and_restart_require_two_step_confirmation_and_send_notice_first(self):
        for action, handler, expected_notice in [
            ("shutdown", telegram_bot.handle_shutdown_prompt, "Shutting down system now"),
            ("restart", telegram_bot.handle_restart_prompt, "Restarting system now"),
        ]:
            call_order = []
            with patch.object(telegram_bot, "bot") as mock_bot, \
                 patch.object(
                     telegram_bot,
                     "execute_power_command",
                     side_effect=lambda act: (call_order.append(("exec", act)), (True, "OK"))[1],
                 ) as mock_exec:
                mock_bot.send_message.side_effect = lambda *a, **kw: call_order.append(("msg", a[1]))

                # Step 1: Requesting power action prompts confirmation without executing OS command
                handler(self._msg(text=action))
                mock_exec.assert_not_called()
                self.assertIn(12345, telegram_bot._pending_power_confirmations)
                self.assertEqual(telegram_bot._pending_power_confirmations[12345]["action"], action)

                # Step 2: Confirming sends final notice BEFORE invoking execute_power_command
                telegram_bot.handle_power_callback(self._call(f"power_confirm:{action}"))
                mock_exec.assert_called_once_with(action)
                msg_indices = [i for i, item in enumerate(call_order) if item[0] == "msg" and expected_notice in item[1]]
                exec_indices = [i for i, item in enumerate(call_order) if item[0] == "exec"]
                self.assertTrue(msg_indices and exec_indices)
                self.assertLess(msg_indices[0], exec_indices[0])

    def test_cancel_expiry_and_intervening_command_abort_safely(self):
        with patch.object(telegram_bot, "bot") as mock_bot, \
             patch.object(telegram_bot, "execute_power_command") as mock_exec:
            # Cancel button
            telegram_bot.handle_shutdown_prompt(self._msg())
            telegram_bot.handle_power_callback(self._call("power_cancel:shutdown"))
            mock_exec.assert_not_called()
            self.assertNotIn(12345, telegram_bot._pending_power_confirmations)

            # Expiry (>45s)
            telegram_bot.handle_restart_prompt(self._msg())
            telegram_bot._pending_power_confirmations[12345]["expires_at"] = time.monotonic() - 1.0
            telegram_bot.handle_power_callback(self._call("power_confirm:restart"))
            mock_exec.assert_not_called()
            self.assertIn("expired", mock_bot.send_message.call_args[0][1].lower())

            # Intervening command aborts pending power action
            telegram_bot.handle_shutdown_prompt(self._msg())
            with patch.object(telegram_bot, "format_torrent_status", return_value="OK"):
                telegram_bot.handle_status(self._msg(text="/status"))
            self.assertNotIn(12345, telegram_bot._pending_power_confirmations)
            mock_exec.assert_not_called()

    def test_unauthorized_user_or_chat_blocked_and_failure_reported(self):
        with patch.object(telegram_bot, "bot") as mock_bot, \
             patch.object(telegram_bot, "execute_power_command", return_value=(False, "Permission denied")) as mock_exec:
            # Unauthorized user & unauthorized chat
            telegram_bot.handle_shutdown_prompt(self._msg(user_id=99999, chat_id=12345))
            telegram_bot.handle_restart_prompt(self._msg(user_id=12345, chat_id=88888))
            self.assertEqual(telegram_bot._pending_power_confirmations, {})
            telegram_bot.handle_power_callback(self._call("power_confirm:shutdown", user_id=99999))
            mock_exec.assert_not_called()

            # Authorized user with failed OS power command reports failure cleanly
            telegram_bot.handle_shutdown_prompt(self._msg())
            telegram_bot.handle_power_callback(self._call("power_confirm:shutdown"))
            mock_exec.assert_called_once_with("shutdown")
            self.assertIn("Permission denied", mock_bot.send_message.call_args[0][1])

    def test_execute_power_command_fallback_and_telegram_actions_tab_docs(self):
        with patch.object(system_monitor.subprocess, "run") as mock_run:
            mock_run.side_effect = [
                SimpleNamespace(returncode=1, stdout="", stderr="su failed"),
                SimpleNamespace(returncode=0, stdout="", stderr=""),
                SimpleNamespace(returncode=0, stdout="", stderr=""),
            ]
            ok, detail = system_monitor.execute_power_command("shutdown")
            self.assertTrue(ok)
            self.assertEqual(detail, "OK")
            self.assertEqual(mock_run.call_count, 2)
            self.assertEqual(mock_run.call_args_list[0][0][0], ["/system/bin/reboot", "-p"])
            self.assertEqual(mock_run.call_args_list[1][0][0], ["su", "-c", "/system/bin/reboot -p"])

            ok_r, detail_r = system_monitor.execute_power_command("restart")
            self.assertTrue(ok_r)
            self.assertEqual(detail_r, "OK")
            self.assertEqual(mock_run.call_args_list[2][0][0], ["/system/bin/reboot"])

        base = os.path.dirname(os.path.dirname(__file__))
        with open(os.path.join(base, "static", "index.html"), "r", encoding="utf-8") as fh:
            html = fh.read()
        self.assertIn("/shutdown", html)
        self.assertIn("Device Shut Down", html)
        self.assertIn("/restart", html)
        self.assertIn("Device Restart", html)


if __name__ == "__main__":
    unittest.main()
