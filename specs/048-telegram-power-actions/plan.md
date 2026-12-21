# Implementation Plan: Telegram Device Shut Down & Restart Actions

**Branch**: `048-telegram-power-actions` | **Date**: 2026-12-21 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `/specs/048-telegram-power-actions/spec.md`

## Summary

Add **Device Shut Down** (`/shutdown`) and **Device Restart** (`/restart`) actions to `modules/telegram_bot.py` with an explicit two-step inline confirmation workflow (45-second TTL, Cancel, intervening-command abort, and expiry handling), extend `modules/system_monitor.py` with a shared `execute_power_command(action)` helper supporting Termux/Android root commands (`tsu -c "svc power shutdown"` / `reboot -p` and `tsu -c "svc power reboot"` / `reboot`), log all lifecycle events, update the **Telegram Actions** tab in `static/index.html`, and verify with unit tests in `tests/test_telegram_power_actions.py`.

## Technical Context

**Language/Version**: Python 3.x (3.15 in dev environment), HTML5  
**Primary Dependencies**: `pyTelegramBotAPI` (`telebot`), Python stdlib (`threading`, `time`, `subprocess`, `shlex`, `logging`) — zero new dependencies  
**Storage**: Thread-safe in-memory dict `_pending_power_confirmations` keyed by `chat_id` (45-second TTL)  
**Testing**: Python `unittest` (`tests.test_telegram_power_actions`, `tests.test_system_monitor`)  
**Target Platform**: Termux/Android (rooted `tsu`) & Windows dev environment  
**Project Type**: Modular Flask + Telegram bot application (`modules/telegram_bot.py`, `modules/system_monitor.py`, `static/index.html`)  
**Performance Goals**: Immediate inline confirmation prompt; final Telegram notice sent synchronously before OS power command  
**Constraints**: Zero new dependencies (Constitution IV); respect `TELGRAM_BOT_ENABLE` and `ALLOWED_USER_ID` / `TELEGRAM_CHAT_ID` (Principle VII); synchronize **Telegram Actions** tab in `static/index.html` (Principle X)  
**Scale/Scope**: Touches `modules/system_monitor.py`, `modules/telegram_bot.py`, `static/index.html`, and `tests/test_telegram_power_actions.py`

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- **I. Modular Blueprint Architecture**: PASS — Power execution helper lives in `modules/system_monitor.py`; Telegram handlers live in `modules/telegram_bot.py`.
- **III. Robust Error Resilience & Fallbacks**: PASS — Graceful fallback from `svc power ...` to `reboot`/`reboot -p` and clean error capture if `tsu` is absent or denied.
- **IV. Minimalist Dependency Policy**: PASS — Zero new dependencies.
- **VII. Telegram Feature Gating**: PASS — Handlers only register/run when `TELGRAM_BOT_ENABLE` is enabled, restricted to authorized user/chat ID.
- **X. Telegram Actions Tab Synchronization**: PASS — Updates `static/index.html` Telegram Actions tab in the same change.
- **XI. Dashboard Access-Control Classification Check**: PASS — Public documentation tab only (`Login Required: No`).

## Project Structure

### Documentation (this feature)

```text
specs/048-telegram-power-actions/
├── plan.md              # This file
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output
├── quickstart.md        # Phase 1 output
├── contracts/           # Phase 1 output
│   └── telegram-power-actions.md
└── tasks.md             # Phase 2 output (/speckit-tasks)
```

### Source Code (repository root)

```text
modules/
├── system_monitor.py    # Shared execute_power_command(action) + execute_device_restart()
└── telegram_bot.py      # Keyboard buttons, /shutdown & /restart handlers, inline Confirm/Cancel callbacks, TTL state, logging

static/
└── index.html           # Telegram Actions tab documentation for /shutdown & /restart

tests/
└── test_telegram_power_actions.py # Unit tests for 2-step flow, Cancel, expiry, intervening command, auth, and command failure
```

**Structure Decision**: Reuse `modules/system_monitor.py` for OS power execution and `modules/telegram_bot.py` for Telegram keyboard + inline callback confirmation state.

## Complexity Tracking

No constitution violations; no complexity exceptions needed.
