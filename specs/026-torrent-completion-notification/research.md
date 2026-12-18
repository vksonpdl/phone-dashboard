# Research: Torrent Completion Telegram Notification

## 1. Completion Detection Mechanism
- **Decision**: Poll `TRANSMISSION_REMOTE -l` periodically (default every 15 seconds) in a daemon thread using `threading.Event.wait()`, reusing `modules.torrents.parse_torrent_list()`.
- **Rationale**: Requires no external Transmission `script-torrent-done` OS-level hook setup, works seamlessly within the existing Python/Flask process, and is directly testable via `unittest` mocks.
- **Alternatives considered**:
  - Transmission `script-torrent-done-filename` shell hook: rejected because it requires external `settings.json` daemon configuration outside the repo and cannot be tested purely within the Python app.

## 2. Duplicate Notification & Startup Baseline
- **Decision**: Baseline any torrents already at `100%` during the initial poll (without notifying), and track notified torrents in an in-memory set keyed by `(torrent_id, name)`.
- **Rationale**: Prevents spamming old completed downloads when the server restarts, while ensuring each newly completed torrent triggers at most one notification. Keying by `(id, name)` also handles Transmission reusing numeric IDs after a torrent is deleted.

## 3. Human-Readable File Size Formatting
- **Decision**: Use the `have` field from `parse_torrent_list()` (which `transmission-remote -l` formats as e.g. `"450.2 MB"` or `"1.45 GB"`), normalizing unit casing/whitespace and falling back to `"Unknown"` when `"None"` or empty; also provide a helper `format_human_size(value)` supporting numeric byte values (`B`, `KB`, `MB`, `GB`, `TB`).
- **Rationale**: Guarantees clean human-readable output whether size comes from `transmission-remote -l` text or raw byte counts.

## 4. Constitution Principle VII (Telegram Feature Gating)
- **Decision**: Start the completion monitor inside `modules/telegram_bot.py:init_bot()`, which checks `is_bot_enabled()` and `ALLOWED_USER_ID`.
- **Rationale**: When `TELGRAM_BOT_ENABLE=false`, `init_bot()` does not run and no monitor thread, `transmission-remote` polling for notifications, or Telegram API calls occur.
