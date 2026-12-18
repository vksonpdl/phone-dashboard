# Contract: Torrent Completion Telegram Notification

## Module Interface (`modules/torrent_notifier.py`)

### `format_human_size(size_value)`
- **Purpose**: Formats a size string (e.g., `"1.45 GB"`, `"None"`) or numeric byte count into a clean human-readable string (`B`, `KB`, `MB`, `GB`, `TB`, or `"Unknown"`).

### `format_completion_message(name, size_text)`
- **Purpose**: Formats the Telegram notification text:
  - Status line: `✅ *Download Completed*` (or `Download Completed`)
  - Torrent / file name
  - Human-readable file size

### `check_and_notify_completed_torrents(fetch_torrents_fn, send_fn)`
- **Purpose**: Executes one poll cycle:
  1. Calls `fetch_torrents_fn()` to retrieve current torrent items.
  2. On the first successful poll (`_baseline_initialized == False`), records all items with `done == "100%"` into `_notified_keys` without sending notifications, and sets `_baseline_initialized = True`.
  3. On subsequent polls, for each item with `done == "100%"` whose `(id, name)` is not in `_notified_keys`, formats the completion message and calls `send_fn(message_text)` inside `try/except Exception` (logging any failure gracefully), marking `(id, name)` as notified so it is not retried endlessly as a duplicate.

### `start_torrent_monitor(fetch_torrents_fn, send_fn, poll_interval_seconds=15)` / `stop_torrent_monitor(timeout=2.0)`
- **Purpose**: Starts/stops the single-instance daemon background thread that invokes `check_and_notify_completed_torrents(...)` every `poll_interval_seconds`.

## Telegram Bot Integration (`modules/telegram_bot.py`)
- Inside `init_bot()`:
  - Only when `is_bot_enabled()` is `True` and `ALLOWED_USER_ID is not None`:
    starts `start_torrent_monitor(...)` using `TRANSMISSION_REMOTE -l` + `parse_torrent_list` and `bot.send_message(ALLOWED_USER_ID, text, parse_mode="Markdown")`.
- When `TELGRAM_BOT_ENABLE=false`:
  - `init_bot()` returns immediately; no monitor thread starts and no Telegram API calls are made.
