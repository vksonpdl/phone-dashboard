import os
import unittest
from unittest.mock import MagicMock, patch

from modules import battery_monitor, telegram_bot


class TestBatteryMonitor(unittest.TestCase):
    def setUp(self):
        battery_monitor.stop_battery_monitor(timeout=1.0)
        battery_monitor.reset_battery_monitor_state()

    def tearDown(self):
        battery_monitor.stop_battery_monitor(timeout=1.0)
        battery_monitor.reset_battery_monitor_state()

    def test_low_battery_warn_triggers_once_and_resets_on_recovery(self):
        dispatched = []
        shutdown = MagicMock()

        result1 = battery_monitor.check_battery_and_alert(
            get_battery_fn=lambda: {"level": "32", "status": "Discharging", "is_charging": False},
            dispatch_fn=lambda t, m: dispatched.append((t, m)),
            shutdown_fn=shutdown,
        )
        # Duplicate poll at 31% is suppressed
        result2 = battery_monitor.check_battery_and_alert(
            get_battery_fn=lambda: {"level": "31", "status": "Discharging", "is_charging": False},
            dispatch_fn=lambda t, m: dispatched.append((t, m)),
            shutdown_fn=shutdown,
        )
        # Recovery above 35% resets hysteresis
        battery_monitor.check_battery_and_alert(
            get_battery_fn=lambda: {"level": "40", "status": "Discharging", "is_charging": False},
            dispatch_fn=lambda t, m: dispatched.append((t, m)),
            shutdown_fn=shutdown,
        )
        result3 = battery_monitor.check_battery_and_alert(
            get_battery_fn=lambda: {"level": "34", "status": "Discharging", "is_charging": False},
            dispatch_fn=lambda t, m: dispatched.append((t, m)),
            shutdown_fn=shutdown,
        )

        self.assertEqual(result1, "WARN")
        self.assertIsNone(result2)
        self.assertEqual(result3, "WARN")
        self.assertEqual(len(dispatched), 2)
        self.assertEqual(dispatched[0][0], "WARN")
        self.assertIn("32%", dispatched[0][1])
        self.assertIn("25%", dispatched[0][1])
        shutdown.assert_not_called()

    def test_critical_battery_triggers_error_alert_and_mandatory_shutdown(self):
        dispatched = []
        shutdown = MagicMock()

        result = battery_monitor.check_battery_and_alert(
            get_battery_fn=lambda: {"level": "24", "status": "Discharging", "is_charging": False},
            dispatch_fn=lambda t, m: dispatched.append((t, m)),
            shutdown_fn=shutdown,
        )

        self.assertEqual(result, "ERROR")
        self.assertEqual(len(dispatched), 1)
        self.assertEqual(dispatched[0][0], "ERROR")
        self.assertIn("shutting down due to low battery", dispatched[0][1].lower())
        shutdown.assert_called_once()

    def test_mandatory_shutdown_executes_even_if_db_and_telegram_fail(self):
        shutdown = MagicMock()

        def failing_persist(_t, _m):
            raise RuntimeError("DB unreachable")

        def failing_notify(_t, _m):
            raise RuntimeError("Telegram API timeout")

        with self.assertLogs("modules.battery_monitor", level="ERROR"):
            result = battery_monitor.check_battery_and_alert(
                get_battery_fn=lambda: {"level": "20", "status": "Discharging", "is_charging": False},
                dispatch_fn=lambda t, m: battery_monitor.dispatch_alert(
                    t, m, persist_fn=failing_persist, notify_fn=failing_notify
                ),
                shutdown_fn=shutdown,
            )

        self.assertEqual(result, "ERROR")
        shutdown.assert_called_once()

    def test_fault_isolation_between_db_and_telegram(self):
        telegram_calls = []
        db_calls = []

        def failing_persist(_t, _m):
            raise RuntimeError("DB down")

        with self.assertLogs("modules.battery_monitor", level="ERROR"):
            res1 = battery_monitor.dispatch_alert(
                "WARN",
                "Low battery 32%",
                persist_fn=failing_persist,
                notify_fn=lambda t, m: telegram_calls.append((t, m)),
            )
            res2 = battery_monitor.dispatch_alert(
                "WARN",
                "Low battery 32%",
                persist_fn=lambda t, m: db_calls.append((t, m)),
                notify_fn=lambda _t, _m: (_ for _ in ()).throw(RuntimeError("TG down")),
            )

        self.assertEqual(res1, {"persisted": False, "notified": True})
        self.assertEqual(res2, {"persisted": True, "notified": False})
        self.assertEqual(len(telegram_calls), 1)
        self.assertEqual(len(db_calls), 1)

    def test_ignores_unknown_status_and_charging_state(self):
        dispatched = []
        shutdown = MagicMock()

        res_unknown = battery_monitor.check_battery_and_alert(
            get_battery_fn=lambda: {"level": "0", "status": "Unknown", "is_charging": False},
            dispatch_fn=lambda t, m: dispatched.append((t, m)),
            shutdown_fn=shutdown,
        )
        res_charging = battery_monitor.check_battery_and_alert(
            get_battery_fn=lambda: {"level": "15", "status": "Charging", "is_charging": True},
            dispatch_fn=lambda t, m: dispatched.append((t, m)),
            shutdown_fn=shutdown,
        )

        self.assertIsNone(res_unknown)
        self.assertIsNone(res_charging)
        self.assertEqual(dispatched, [])
        shutdown.assert_not_called()

    def test_telegram_gating_skips_send_when_disabled(self):
        fake_bot = MagicMock()
        with patch.dict(os.environ, {"TELGRAM_BOT_ENABLE": "false"}), patch.object(
            telegram_bot, "bot", fake_bot
        ), patch.object(telegram_bot, "ALLOWED_USER_ID", 123456):
            sent = battery_monitor._send_telegram_alert("WARN", "Low battery")

        self.assertFalse(sent)
        fake_bot.send_message.assert_not_called()


if __name__ == "__main__":
    unittest.main()
