# Data Model: Telegram Bot Enable Flag

**Feature**: `007-telegram-bot-toggle` | **Date**: 2026-12-17

## Configuration Entity

### `TELGRAM_BOT_ENABLE` (Environment Variable)
- **Type**: Boolean string (case-insensitive)
- **Default**: `"true"` (when unset or empty/whitespace)
- **Accepted Truthy Values**: `"true"`, `"1"`, `"yes"`, `"on"`
- **Accepted Falsy Values**: `"false"`, `"0"`, `"no"`, `"off"`
- **Invalid Values**: Any other non-empty string raises `RuntimeError`

## State Transitions

- **`TELGRAM_BOT_ENABLE` evaluates to `True`**:
  - Validates `BOT_TOKEN`, `ALLOWED_USER_ID`, `DOWNLOAD_DIR`, `TRANSMISSION_REMOTE`
  - Instantiates `TeleBot`, registers handlers, starts daemon polling thread (`_bot_started = True`)
- **`TELGRAM_BOT_ENABLE` evaluates to `False`**:
  - Skips env var validation, `TeleBot` instantiation, and polling thread (`_bot_started = False`)
