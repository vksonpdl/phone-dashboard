# Implementation Plan: Battery Monitoring Alerts & Auto-Shutdown

**Branch**: `029-battery-monitoring-alerts` | **Date**: 2026-12-18 | **Spec**: [spec.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/029-battery-monitoring-alerts/spec.md)
**Input**: Feature specification from `specs/029-battery-monitoring-alerts/spec.md`

## Summary

Add a background battery monitoring and dual-channel alerting module (`modules/battery_monitor.py`) that periodically checks `modules.system_info.get_battery()`:
- **Low Battery Warning (`WARN` at `< 35%`, `>= 25%`)**: Dispatches a `WARN` alert via `POST /api/alerts` (with `X-API-Key` header if configured) and sends a Telegram notification to `ALLOWED_USER_ID` (when `TELGRAM_BOT_ENABLE` is true) containing the current battery percentage and warning of automatic shutdown at `25%`. Suppresses duplicate warnings until battery recovers `>= 35%` or begins charging.
- **Critical Low Battery Shutdown (`ERROR` at `< 25%`)**: Independently attempts `POST /api/alerts` (`alert_type="ERROR"`) and Telegram notification (when `TELGRAM_BOT_ENABLE` is true) stating the device is shutting down due to low battery to prevent battery drain, then **mandatorily** executes the device shutdown command even if DB persistence or Telegram notification fails.

## Technical Context

**Language/Version**: Python 3.x (stdlib `threading`, `urllib.request`, `json`, `subprocess`, `shlex`, `logging`)
**Primary Dependencies**: Existing `modules/system_info.py` (`get_battery`), `modules/telegram_bot.py` (`is_bot_enabled`, `bot`, `ALLOWED_USER_ID`), and `POST /api/alerts` (`modules/alerts.py`)
**Storage**: Reuses `alerts` PostgreSQL table via `POST /api/alerts`
**Testing**: `unittest` (`tests/test_battery_monitor.py`) with mocked `get_battery`, `POST /api/alerts`, `bot.send_message`, and `shutdown_fn`
**Target Platform**: Android/Termux (with safe fallback when `/sys/class/power_supply/battery` is absent)
**Project Type**: Backend background monitor module
**Performance Goals**: Non-blocking daemon thread using `threading.Event.wait(poll_interval_seconds=60)`
**Constraints**: Zero new external dependencies; mandatory shutdown must never be blocked by DB/Telegram failures; zero Telegram API calls when `TELGRAM_BOT_ENABLE=false`
**Scale/Scope**: Single background monitor thread + unit tests

## Constitution Check

- **I. Modular Blueprint Architecture**: Pass — isolated in `modules/battery_monitor.py` without modifying unrelated modules.
- **II. Lightweight Vanilla Frontend**: N/A — alerts appear automatically in the existing Alerts tab.
- **III. Robust Error Resilience & Fallbacks**: Pass — ignores `"Unknown"` fallback telemetry on non-Android hosts; wraps DB, Telegram, and shutdown calls in error handling.
- **IV. Minimalist Dependency Policy**: Pass — stdlib `urllib.request`, `threading`, `subprocess` only.
- **V. Simplicity & Maintainability**: Pass — clean single-purpose functions with dependency injection for testing.
- **VI. Documentation Synchronization**: Pass — `docs/features.md`, `docs/api.md`, and `docs/contributing.md` updated in the same change set.
- **VII. Telegram Feature Gating**: Pass — Telegram notifications check `is_bot_enabled()` and do nothing when `TELGRAM_BOT_ENABLE=false`.
- **VIII. Mandatory Confirmation for Data-Modifying UI Actions**: N/A — automated backend monitoring.
- **IX. Dual-Channel Alerting & Fault Isolation**: Pass — `POST /api/alerts` and Telegram notification run in independent `try/except` blocks; neither failure blocks the other or mandatory shutdown.

## Project Structure

### Documentation (this feature)

```text
specs/029-battery-monitoring-alerts/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── battery-monitoring-alerts.md
└── tasks.md             # Created by /speckit-tasks
```

### Source Code (repository root)

```text
modules/
└── battery_monitor.py   # New: dual-channel alert dispatcher, threshold evaluator, shutdown executor, daemon monitor

tests/
└── test_battery_monitor.py  # New: unit tests for WARN <35%, ERROR <25%, mandatory shutdown on DB/Telegram failure, charging/Unknown guards, TELGRAM_BOT_ENABLE=false
```
