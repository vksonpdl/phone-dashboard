import os
import threading
import unittest
from unittest.mock import MagicMock, patch

from modules import telegram_bot, torrent_notifier


class TestTorrentNotifier(unittest.TestCase):
    def setUp(self):
        torrent_notifier.stop_torrent_monitor(timeout=1.0)
        torrent_notifier.reset_notifier_state()

    def tearDown(self):
        torrent_notifier.stop_torrent_monitor(timeout=1.0)
        torrent_notifier.reset_notifier_state()

    def test_format_human_size(self):
        self.assertEqual(torrent_notifier.format_human_size("1.45 GB"), "1.45 GB")
        self.assertEqual(torrent_notifier.format_human_size("450.2 MB"), "450.2 MB")
        self.assertEqual(torrent_notifier.format_human_size("800 kB"), "800 KB")
        self.assertEqual(torrent_notifier.format_human_size(5 * 1024 * 1024), "5.00 MB")
        self.assertEqual(torrent_notifier.format_human_size("None"), "Unknown")
        self.assertEqual(torrent_notifier.format_human_size(None), "Unknown")

    def test_format_completion_message_contains_required_fields(self):
        msg = torrent_notifier.format_completion_message("Ubuntu.iso", "2.35 GB")
        self.assertIn("Download Completed", msg)
        self.assertIn("Ubuntu.iso", msg)
        self.assertIn("2.35 GB", msg)

    def test_baseline_skips_preexisting_and_notifies_new_completion_once(self):
        polls = [
            [
                {"id": "1", "done": "100%", "have": "1.20 GB", "name": "OldMovie.mkv"},
                {"id": "2", "done": "45%", "have": "450.0 MB", "name": "NewAlbum.zip"},
            ],
            [
                {"id": "1", "done": "100%", "have": "1.20 GB", "name": "OldMovie.mkv"},
                {"id": "2", "done": "100%", "have": "980.5 MB", "name": "NewAlbum.zip"},
            ],
            [
                {"id": "1", "done": "100%", "have": "1.20 GB", "name": "OldMovie.mkv"},
                {"id": "2", "done": "100%", "have": "980.5 MB", "name": "NewAlbum.zip"},
            ],
        ]
        sent = []
        fetch = lambda: polls.pop(0)

        # First poll establishes baseline without sending notifications
        self.assertEqual(torrent_notifier.check_and_notify_completed_torrents(fetch, sent.append), 0)
        self.assertEqual(sent, [])

        # Second poll detects newly completed NewAlbum.zip
        self.assertEqual(torrent_notifier.check_and_notify_completed_torrents(fetch, sent.append), 1)
        self.assertEqual(len(sent), 1)
        self.assertIn("Download Completed", sent[0])
        self.assertIn("NewAlbum.zip", sent[0])
        self.assertIn("980.5 MB", sent[0])

        # Third poll does not send duplicate notification
        self.assertEqual(torrent_notifier.check_and_notify_completed_torrents(fetch, sent.append), 0)
        self.assertEqual(len(sent), 1)

    def test_send_failure_is_logged_gracefully_without_crashing(self):
        polls = [
            [{"id": "1", "done": "50%", "have": "200 MB", "name": "FileA.iso"}],
            [
                {"id": "1", "done": "100%", "have": "400 MB", "name": "FileA.iso"},
                {"id": "2", "done": "100%", "have": "1.1 GB", "name": "FileB.iso"},
            ],
        ]
        sent = []

        def flaky_send(msg):
            if "FileA.iso" in msg:
                raise RuntimeError("Telegram API error")
            sent.append(msg)

        fetch = lambda: polls.pop(0)
        torrent_notifier.check_and_notify_completed_torrents(fetch, flaky_send)
        with self.assertLogs("modules.torrent_notifier", level="ERROR"):
            count = torrent_notifier.check_and_notify_completed_torrents(fetch, flaky_send)

        self.assertEqual(count, 1)
        self.assertEqual(len(sent), 1)
        self.assertIn("FileB.iso", sent[0])

    def test_fetch_failure_is_logged_gracefully(self):
        def broken_fetch():
            raise RuntimeError("transmission-remote unavailable")

        with self.assertLogs("modules.torrent_notifier", level="ERROR"):
            count = torrent_notifier.check_and_notify_completed_torrents(broken_fetch, lambda _: None)
        self.assertEqual(count, 0)

    def test_init_bot_skips_torrent_monitor_when_disabled(self):
        with patch.dict(os.environ, {"TELGRAM_BOT_ENABLE": "false"}), patch.object(
            telegram_bot, "_bot_started", False
        ), patch.object(telegram_bot, "ALLOWED_USER_ID", 123456), patch.object(
            telegram_bot, "start_torrent_monitor"
        ) as mock_monitor, patch.object(telegram_bot.threading, "Thread"):
            telegram_bot.init_bot()

        mock_monitor.assert_not_called()

    def test_init_bot_starts_torrent_monitor_when_enabled(self):
        fake_bot = MagicMock()
        with patch.dict(os.environ, {"TELGRAM_BOT_ENABLE": "true"}), patch.object(
            telegram_bot, "_bot_started", False
        ), patch.object(telegram_bot, "ALLOWED_USER_ID", 987654321), patch.object(
            telegram_bot, "bot", fake_bot
        ), patch.object(telegram_bot, "start_torrent_monitor") as mock_monitor, patch.object(
            telegram_bot.threading, "Thread"
        ):
            telegram_bot.init_bot()

            mock_monitor.assert_called_once()
            telegram_bot._send_torrent_completion_message("Download Completed: Test.iso (1.5 GB)")
            fake_bot.send_message.assert_called_once_with(
                987654321,
                "Download Completed: Test.iso (1.5 GB)",
                parse_mode="Markdown",
            )


if __name__ == "__main__":
    unittest.main()
