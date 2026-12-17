# Implementation Plan: Telegram Bot Enable Flag

**Branch**: `007-telegram-bot-toggle` | **Date**: 2026-12-17 | **Spec**: [spec.md](file:///C:/USER_FILES/REPO/phone-dashboard/specs/007-telegram-bot-toggle/spec.md)

**Input**: Feature specification from `/specs/007-telegram-bot-toggle/spec.md`

## Summary

Add support for the `TELGRAM_BOT_ENABLE` environment variable (defaulting to `true`) in `modules/telegram_bot.py`. When `TELGRAM_BOT_ENABLE` evaluates to `false`, the module skips Telegram credential validation, `TeleBot` instantiation, and background polling so the dashboard runs cleanly on a laptop without Telegram configuration, while `GET /api/telegram/status` reports `{"running": false, "enabled": false}`. When unset or `true`, existing mobile behavior is preserved unchanged.

## Technical Context

**Language/Version**: Python 3.x  
**Primary Dependencies**: Python standard library + `flask` (+ `pyTelegramBotAPI` when `TELGRAM_BOT_ENABLE` is enabled)  
**Storage**: N/A (environment variable configuration)  
**Testing**: `unittest` (`tests/test_telegram_bot.py`)  
**Target Platform**: Mobile (Android/Termux) and Laptop (Windows/macOS/Linux)  
**Project Type**: Modular Flask Blueprint (`modules/telegram_bot.py`)  
**Constraints**: Zero new dependencies; `app.py` auto-discovery unchanged; update documentation per Constitution Principle VI  

## Constitution Check

- **I. Modular Blueprint Architecture**: PASS — Changes stay encapsulated in `modules/telegram_bot.py`.
- **II. Lightweight Vanilla Frontend**: PASS — No frontend changes.
- **III. Robust Error Resilience & Fallbacks**: PASS — Disabling the bot cleanly bypasses Telegram credentials and polling without impacting other modules.
- **IV. Minimalist Dependency Policy**: PASS — Zero new dependencies.
- **V. Simplicity & Maintainability**: PASS — Minimal, focused boolean helper and conditional initialization.
- **VI. Documentation Synchronization**: PASS — `README.md`, `docs/features.md`, `docs/api.md`, and `docs/contributing.md` updated in the same change.

## Project Structure

### Documentation (this feature)

```text
specs/007-telegram-bot-toggle/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── telegram-toggle-api.md
└── tasks.md
```

### Source Code (repository root)

```text
modules/
└── telegram_bot.py       # Add is_bot_enabled() and guard bot setup/polling
tests/
└── test_telegram_bot.py  # Unit tests for TELGRAM_BOT_ENABLE=false/true/unset/invalid
README.md                 # Document TELGRAM_BOT_ENABLE for laptop vs mobile
docs/
├── features.md           # Document TELGRAM_BOT_ENABLE behavior
├── api.md                # Document TELGRAM_BOT_ENABLE env var & /api/telegram/status response
└── contributing.md       # Update tests/ list
```

## Complexity Tracking

No constitution violations; no complexity exceptions required.
