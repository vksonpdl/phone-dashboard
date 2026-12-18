# Implementation Plan: Torrent Completion Telegram Notification

**Branch**: `026-torrent-completion-notification` | **Date**: 2026-12-18 | **Spec**: [spec.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/026-torrent-completion-notification/spec.md)
**Input**: Feature specification from `specs/026-torrent-completion-notification/spec.md`

## Summary

Add an automatic Telegram notification feature for completed torrent downloads in `modules/torrent_notifier.py`, wired into `modules/telegram_bot.py` (`init_bot()`). When Telegram is enabled (`TELGRAM_BOT_ENABLE` is not `false`), a background daemon monitor periodically queries `transmission-remote -l` (reusing `parse_torrent_list` from `modules/torrents.py`), baselines already-completed torrents at startup, and sends a single Telegram message to `ALLOWED_USER_ID` whenever a torrent transitions to `100%` complete. Each notification includes `"Download Completed"`, the torrent/file name, and the human-readable file size (`MB`, `GB`, etc.). All Telegram API or `transmission-remote` errors are logged gracefully without crashing or interrupting torrent operations.

## Technical Context

**Language/Version**: Python 3.x (existing Flask + pyTelegramBotAPI backend)
**Primary Dependencies**: Python standard library (`threading`, `subprocess`, `logging`), `telebot` (`modules/telegram_bot.py`), `parse_torrent_list` (`modules/torrents.py`)
**Storage**: In-memory set of notified torrent identifiers (`(id, name)` / `id`) to prevent duplicate alerts per process lifecycle
**Testing**: `unittest` (`python -m unittest discover -s tests`) with mocked `subprocess.run` and mocked `bot.send_message`
**Target Platform**: Android/Termux (`transmission-remote`) and Linux/Windows hosts
**Project Type**: Backend helper module + Telegram bot integration
**Performance Goals**: Lightweight polling via `threading.Event.wait(poll_interval_seconds=15)` with 5s subprocess timeout
**Constraints**: Zero new external dependencies; must not start or require Telegram credentials when `TELGRAM_BOT_ENABLE=false` (Constitution Principle VII)
**Scale/Scope**: Single-user Telegram notification monitor (1 background daemon thread)

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- **I. Modular Blueprint Architecture**: Pass — completion detection and notification formatting live in `modules/torrent_notifier.py`, integrated cleanly in `modules/telegram_bot.py` (`init_bot()`), reusing `parse_torrent_list` from `modules/torrents.py`.
- **II. Lightweight Vanilla Frontend**: N/A — no frontend changes.
- **III. Robust Error Resilience & Fallbacks**: Pass — handles missing `transmission-remote`, subprocess timeouts, non-zero exit codes, and `bot.send_message` exceptions via logging without crashing.
- **IV. Minimalist Dependency Policy**: Pass — uses Python stdlib and existing `telebot` only.
- **V. Simplicity & Maintainability**: Pass — simple in-memory state + `threading.Event.wait()` polling loop; no external job queues or DB tables.
- **VI. Documentation Synchronization**: Pass — design docs and `docs/features.md` / `docs/contributing.md` updated in the same change set.
- **VII. Telegram Feature Gating**: Pass — monitor only starts inside `init_bot()` when `is_bot_enabled()` is `True`; when `TELGRAM_BOT_ENABLE=false`, zero threads start, zero Telegram API calls are made, and zero Telegram env vars are required.

## Project Structure

### Documentation (this feature)

```text
specs/026-torrent-completion-notification/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── torrent-completion-notification.md
└── tasks.md             # Created by /speckit-tasks
```

### Source Code (repository root)

```text
modules/
├── torrent_notifier.py  # New: torrent completion detection, human-readable size formatting, message dispatch, daemon monitor
├── torrents.py          # Reused: parse_torrent_list()
└── telegram_bot.py      # Updated: start torrent completion monitor inside init_bot() when bot is enabled

tests/
└── test_torrent_notifier.py  # New: unit tests for completion trigger, message format, deduplication, error handling, and TELGRAM_BOT_ENABLE=false
```

**Structure Decision**: Isolate torrent completion detection and notification formatting in `modules/torrent_notifier.py` and start it from `modules/telegram_bot.py` (`init_bot()`) so Telegram gating (`TELGRAM_BOT_ENABLE`) is enforced in one place.
