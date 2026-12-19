# Implementation Plan: Telegram Cloudflare Quick Tunnel Management

**Branch**: `030-telegram-cloudflared-tunnel` | **Date**: 2026-12-18 | **Spec**: [spec.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/030-telegram-cloudflared-tunnel/spec.md)
**Input**: Feature specification from `specs/030-telegram-cloudflared-tunnel/spec.md`

## Summary

Add **Start cloudflared** and **Stop cloudflared** Telegram bot actions (restricted to `ALLOWED_USER_ID` when `TELGRAM_BOT_ENABLE` is enabled) backed by a dedicated tunnel lifecycle manager `modules/cloudflared_tunnel.py`:
- **Start cloudflared** (`/startcloudflared` or `"Start cloudflared"`): Cleanly terminates any existing `cloudflared` process and cancels any active 1-hour auto-stop timer, reads `CLOUDFLARED_ALLOWED_MAIL` from environment configuration, launches `cloudflared tunnel --url http://localhost:8080 --allowed-mail <CLOUDFLARED_ALLOWED_MAIL>`, extracts the `https://<subdomain>.trycloudflare.com` URL from captured output logs, schedules a 3600-second (`1`-hour) auto-stop `threading.Timer`, and replies on Telegram with the URL and auto-termination note.
- **Stop cloudflared** (`/stopcloudflared` or `"Stop cloudflared"`): Checks if `cloudflared` is running; if so, terminates it, cancels the 1-hour timer, and confirms on Telegram; otherwise replies that `cloudflared` is not currently running.
- **Error Handling & Alert Persistence**: On start/stop failure or URL timeout, replies once to the user on Telegram with a clear error message and persists a `WARN` alert to the `alerts` table via `POST /api/alerts` (`_persist_alert_via_api`) without triggering a duplicate Telegram alert notification.

## Technical Context

**Language/Version**: Python 3.x (stdlib `subprocess`, `threading`, `re`, `logging`, `os`)
**Primary Dependencies**: Existing `telebot` (`modules/telegram_bot.py`), `modules/battery_monitor.py` (`_persist_alert_via_api`)
**Storage**: Reuses `alerts` PostgreSQL table via `POST /api/alerts` for `WARN` failure records; in-memory runtime process/timer state
**Testing**: `unittest` (`tests/test_cloudflared_tunnel.py`) with mocked `subprocess.Popen`, `threading.Timer`, `_persist_alert_via_api`, and `bot`
**Target Platform**: Android/Termux and Linux/Windows hosts with `cloudflared` installed
**Project Type**: Backend helper module + Telegram bot handlers
**Performance Goals**: Non-blocking background tunnel process; bounded startup URL extraction timeout (default `20`s)
**Constraints**: Zero new external dependencies; restricted to `ALLOWED_USER_ID`; disabled when `TELGRAM_BOT_ENABLE=false` (Principle VII); single Telegram error reply on failures
**Scale/Scope**: Single active `cloudflared` Quick Tunnel process per host

## Constitution Check

- **I. Modular Blueprint Architecture**: Pass — process/timer management isolated in `modules/cloudflared_tunnel.py`, wired cleanly into `modules/telegram_bot.py`.
- **II. Lightweight Vanilla Frontend**: N/A — Telegram bot + existing Alerts DB/tab.
- **III. Robust Error Resilience & Fallbacks**: Pass — handles missing `cloudflared` binary, early exit, URL timeout, stop errors, and DB alert persistence failures gracefully.
- **IV. Minimalist Dependency Policy**: Pass — Python stdlib `subprocess` + `threading` + `re` only.
- **V. Simplicity & Maintainability**: Pass — clean thread-safe process/timer state with dependency injection for testing.
- **VI. Documentation Synchronization**: Pass — `docs/features.md` and `docs/contributing.md` updated in the same change set.
- **VII. Telegram Feature Gating**: Pass — handlers only register/run inside `modules/telegram_bot.py` when `is_bot_enabled()` is `True`.
- **VIII. Mandatory Confirmation for Data-Modifying UI Actions**: N/A — Telegram command actions.
- **IX. Dual-Channel Alerting & Fault Isolation**: Pass (with explicit spec refinement) — on command failure, DB `WARN` alert persists via `POST /api/alerts` inside `try/except`, while duplicate Telegram alert dispatch is intentionally omitted because the command already sends a direct Telegram reply.

## Project Structure

### Documentation (this feature)

```text
specs/030-telegram-cloudflared-tunnel/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── cloudflared-tunnel.md
└── tasks.md             # Created by /speckit-tasks
```

### Source Code (repository root)

```text
modules/
├── cloudflared_tunnel.py  # New: Quick Tunnel start/stop lifecycle, URL regex extraction, 1-hour auto-stop timer
└── telegram_bot.py        # Updated: Start/Stop cloudflared keyboard buttons, command/text handlers, single-reply + WARN DB alert on failure

tests/
└── test_cloudflared_tunnel.py  # New: unit tests for start/replace/URL extraction, 1h timer, stop/idle, error + WARN DB alert without duplicate Telegram alert, auth & TELGRAM_BOT_ENABLE=false
```
