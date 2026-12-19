# Implementation Plan: Device Info CPU Usage & Startup Telegram Notification

**Branch**: `034-startup-device-info-cpu` | **Date**: 2026-12-19 | **Spec**: [spec.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/034-startup-device-info-cpu/spec.md)
**Input**: Feature specification from `specs/034-startup-device-info-cpu/spec.md`

## Summary

1. **Device Info CPU Usage**:
   - Include `"cpu_percent": get_cpu_percent()` in `modules/system_info.py:get_device()` (complementing `/api/system`'s `cpu.percent`).
   - Update `modules/telegram_bot.py:format_device_info()` to display the current CPU usage percentage (`⚙️ *CPU:*` -> `• Usage: \`<pct>%\`` or `N/A` fallback).
2. **Startup Telegram Notification**:
   - Add `send_startup_device_info()` in `modules/telegram_bot.py` that checks `is_bot_enabled()`, `bot`, and `ALLOWED_USER_ID`, sends `"🚀 *Application Started*\n\n" + format_device_info()` to `ALLOWED_USER_ID`, and wraps the call in `try/except Exception` with graceful error logging so Telegram failures never crash or block Flask startup.
   - Invoke `send_startup_device_info()` in `app.py` (`if __name__ == "__main__":`) after services (`start_battery_monitor()`, `start_system_monitor()`) initialize.

## Technical Context

**Language/Version**: Python 3.x (Flask + pyTelegramBotAPI)
**Primary Dependencies**: Existing `modules/system_info.py` (`get_cpu_percent`, `get_device`), `modules/telegram_bot.py` (`format_device_info`, `is_bot_enabled`, `bot`, `ALLOWED_USER_ID`), `app.py`
**Storage**: N/A
**Testing**: `unittest` (`tests/test_telegram_bot.py`, `tests/test_system_info.py`)
**Target Platform**: Android/Termux and Linux/Windows hosts
**Project Type**: Backend + Telegram bot startup integration
**Performance Goals**: Non-blocking startup notification with graceful failure recovery
**Constraints**: Zero new dependencies; disabled when `TELGRAM_BOT_ENABLE=false` (Principle VII); never crash Flask startup if Telegram fails
**Scale/Scope**: `modules/system_info.py`, `modules/telegram_bot.py`, `app.py`, `tests/`, `docs/`

## Constitution Check

- **I. Modular Blueprint Architecture**: Pass — uses existing `system_info.py`, `telegram_bot.py`, and `app.py`.
- **II. Lightweight Vanilla Frontend**: N/A.
- **III. Robust Error Resilience & Fallbacks**: Pass — `"N/A"`/`null` CPU fallback and `try/except` wrapper on startup Telegram notification.
- **IV. Minimalist Dependency Policy**: Pass — zero new dependencies.
- **V. Simplicity & Maintainability**: Pass — minimal, targeted additions.
- **VI. Documentation Synchronization**: Pass — `docs/features.md` updated.
- **VII. Telegram Feature Gating**: Pass — `send_startup_device_info()` checks `is_bot_enabled()` and sends nothing when `TELGRAM_BOT_ENABLE=false`.
- **VIII–IX**: N/A.

## Project Structure

### Documentation (this feature)

```text
specs/034-startup-device-info-cpu/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
└── tasks.md             # Created by /speckit-tasks
```

### Source Code (repository root)

```text
app.py                      # Updated: call send_startup_device_info() after service init
modules/
├── system_info.py          # Updated: include cpu_percent in get_device()
└── telegram_bot.py         # Updated: include CPU usage in format_device_info(), add send_startup_device_info()

tests/
├── test_system_info.py     # Updated: assert cpu_percent in get_device() and /api/system
└── test_telegram_bot.py    # Updated: test CPU in format_device_info(), startup notification when enabled/disabled, and error resilience
```
