import os
import unittest
from unittest.mock import MagicMock, patch

from modules import battery_monitor, system_monitor, telegram_bot


class TestSystemMonitor(unittest.TestCase):
    def setUp(self):
        system_monitor.stop_system_monitor(timeout=1.0)
        system_monitor.reset_system_monitor_state()

    def tearDown(self):
        system_monitor.stop_system_monitor(timeout=1.0)
        system_monitor.reset_system_monitor_state()

    def test_high_temperature_triggers_error_and_mandatory_restart(self):
        dispatched = []
        restart = MagicMock()

        res = system_monitor.check_temperature_and_alert(
            get_battery_fn=lambda: {"temp_c": 45.2},
            dispatch_fn=lambda t, m: dispatched.append((t, m)),
            restart_fn=restart,
        )

        self.assertEqual(res, "ERROR")
        self.assertEqual(len(dispatched), 1)
        self.assertEqual(dispatched[0][0], "ERROR")
        self.assertIn("45.2", dispatched[0][1])
        self.assertIn("restarting due to high temperature", dispatched[0][1].lower())
        restart.assert_called_once()

    def test_temperature_mandatory_restart_survives_db_and_telegram_failures(self):
        restart = MagicMock()
        with self.assertLogs("modules.battery_monitor", level="ERROR"):
            res = system_monitor.check_temperature_and_alert(
                get_battery_fn=lambda: {"temp_c": 47.0},
                dispatch_fn=lambda t, m: battery_monitor.dispatch_alert(
                    t,
                    m,
                    persist_fn=lambda _t, _m: (_ for _ in ()).throw(RuntimeError("DB down")),
                    notify_fn=lambda _t, _m: (_ for _ in ()).throw(RuntimeError("TG down")),
                ),
                restart_fn=restart,
            )

        self.assertEqual(res, "ERROR")
        restart.assert_called_once()

    def test_temperature_ignores_na_and_normal_readings(self):
        dispatched = []
        restart = MagicMock()

        self.assertIsNone(
            system_monitor.check_temperature_and_alert(
                get_battery_fn=lambda: {"temp_c": "N/A"},
                dispatch_fn=lambda t, m: dispatched.append((t, m)),
                restart_fn=restart,
            )
        )
        self.assertIsNone(
            system_monitor.check_temperature_and_alert(
                get_battery_fn=lambda: {"temp_c": 41.9},
                dispatch_fn=lambda t, m: dispatched.append((t, m)),
                restart_fn=restart,
            )
        )
        self.assertEqual(dispatched, [])
        restart.assert_not_called()

    def test_cpu_ram_warning_above_80_includes_top_offenders_and_93_restart_notice(self):
        dispatched = []
        restart = MagicMock()
        offenders = ["python3 (CPU 55.0%, MEM 22.0%)", "transmission (CPU 20.0%, MEM 12.0%)"]

        res1 = system_monitor.check_cpu_ram_and_alert(
            get_cpu_fn=lambda: 84.5,
            get_ram_fn=lambda: {"percent": 60.0},
            dispatch_fn=lambda t, m: dispatched.append((t, m)),
            restart_fn=restart,
            top_offenders_fn=lambda _n: offenders,
        )
        res2 = system_monitor.check_cpu_ram_and_alert(
            get_cpu_fn=lambda: 86.0,
            get_ram_fn=lambda: {"percent": 82.0},
            dispatch_fn=lambda t, m: dispatched.append((t, m)),
            restart_fn=restart,
            top_offenders_fn=lambda _n: offenders,
        )
        system_monitor.check_cpu_ram_and_alert(
            get_cpu_fn=lambda: 50.0,
            get_ram_fn=lambda: {"percent": 55.0},
            dispatch_fn=lambda t, m: dispatched.append((t, m)),
            restart_fn=restart,
            top_offenders_fn=lambda _n: offenders,
        )
        res3 = system_monitor.check_cpu_ram_and_alert(
            get_cpu_fn=lambda: 70.0,
            get_ram_fn=lambda: {"percent": 83.2},
            dispatch_fn=lambda t, m: dispatched.append((t, m)),
            restart_fn=restart,
            top_offenders_fn=lambda _n: offenders,
        )

        self.assertEqual(res1, "WARN")
        self.assertIsNone(res2)
        self.assertEqual(res3, "WARN")
        self.assertEqual(len(dispatched), 2)
        self.assertIn("CPU: 84.5%", dispatched[0][1])
        self.assertIn("python3 (CPU 55.0%, MEM 22.0%)", dispatched[0][1])
        self.assertIn("automatically restarted", dispatched[0][1].lower())
        self.assertIn("93%", dispatched[0][1])
        restart.assert_not_called()

    def test_cpu_ram_critical_above_93_includes_top_offenders_and_mandatory_restart(self):
        restart = MagicMock()
        dispatched = []
        offenders = ["ffmpeg (CPU 72.1%, MEM 18.0%)", "python3 (CPU 21.0%, MEM 15.5%)"]

        # 92% is below 93%, so only WARN triggers, not ERROR/restart
        res_92 = system_monitor.check_cpu_ram_and_alert(
            get_cpu_fn=lambda: 92.0,
            get_ram_fn=lambda: {"percent": 60.0},
            dispatch_fn=lambda t, m: dispatched.append((t, m)),
            restart_fn=restart,
            top_offenders_fn=lambda _n: offenders,
        )
        self.assertEqual(res_92, "WARN")
        restart.assert_not_called()

        with self.assertLogs("modules.battery_monitor", level="ERROR"):
            res_94 = system_monitor.check_cpu_ram_and_alert(
                get_cpu_fn=lambda: 94.0,
                get_ram_fn=lambda: {"percent": 94.5},
                dispatch_fn=lambda t, m: (
                    dispatched.append((t, m)),
                    battery_monitor.dispatch_alert(
                        t,
                        m,
                        persist_fn=lambda _t, _m: (_ for _ in ()).throw(RuntimeError("DB down")),
                        notify_fn=lambda _t, _m: (_ for _ in ()).throw(RuntimeError("TG down")),
                    ),
                ),
                restart_fn=restart,
                top_offenders_fn=lambda _n: offenders,
            )

        self.assertEqual(res_94, "ERROR")
        self.assertEqual(dispatched[-1][0], "ERROR")
        self.assertIn("CPU: 94.0%", dispatched[-1][1])
        self.assertIn("RAM: 94.5%", dispatched[-1][1])
        self.assertIn("ffmpeg (CPU 72.1%, MEM 18.0%)", dispatched[-1][1])
        self.assertIn("restarting due to critical cpu/memory usage", dispatched[-1][1].lower())
        restart.assert_called_once()

    def test_parse_ps_output_returns_top_offenders(self):
        sample = (
            "COMMAND         %CPU %MEM\n"
            "idle_proc        0.1  1.0\n"
            "python3         64.2 14.5\n"
            "transmission    18.0 32.1\n"
            "ffmpeg          12.0  4.2\n"
        )
        top = system_monitor._parse_ps_output(sample, limit=3)
        self.assertEqual(len(top), 3)
        self.assertTrue(top[0].startswith("python3"))
        self.assertTrue(top[1].startswith("transmission"))

    def test_telegram_gating_when_disabled(self):
        fake_bot = MagicMock()
        with patch.dict(os.environ, {"TELGRAM_BOT_ENABLE": "false"}), patch.object(
            telegram_bot, "bot", fake_bot
        ), patch.object(telegram_bot, "ALLOWED_USER_ID", 123456):
            res = battery_monitor.dispatch_alert(
                "WARN",
                "CPU: 85.0%",
                persist_fn=lambda _t, _m: None,
            )

        self.assertEqual(res, {"persisted": True, "notified": False})
        fake_bot.send_message.assert_not_called()


if __name__ == "__main__":
    unittest.main()
