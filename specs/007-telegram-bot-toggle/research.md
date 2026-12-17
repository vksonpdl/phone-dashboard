# Research: Telegram Bot Enable Flag

**Feature**: `007-telegram-bot-toggle` | **Date**: 2026-12-17

## Decisions

### 1. Flag Name & Boolean Parsing
- **Decision**: Read `TELGRAM_BOT_ENABLE` (exact name requested by user) via a helper `is_bot_enabled()` in `modules/telegram_bot.py`.
- **Parsing rules**:
  - Unset, `None`, or empty/whitespace `""` → `True` (default enabled for mobile).
  - Case-insensitive `"true"`, `"1"`, `"yes"`, `"on"` → `True`.
  - Case-insensitive `"false"`, `"0"`, `"no"`, `"off"` → `False`.
  - Any other non-empty value → raise `RuntimeError` with a clear message so typos do not silently start or skip the bot.
- **Rationale**: Preserves zero-config mobile startup (`FR-002`) while supporting common shell boolean values (`FR-003`) and failing loudly on typos.
- **Alternatives considered**:
  - Treating any non-`"false"` string as `True`: Rejected because a typo like `TELGRAM_BOT_ENABLE=flase` on a laptop would silently start the bot.

### 2. Guarding Import-Time Initialization
- **Decision**: Keep `bp = Blueprint("telegram_bot", __name__, url_prefix="/api/telegram")` and `@bp.get("/status")` always registered, while moving `required_env(...)` lookups, `telebot.TeleBot(...)` instantiation, handler registration, and `init_bot()` behind `is_bot_enabled()`.
- **Rationale**: Allows `app.py` auto-discovery to import `modules/telegram_bot.py` on a laptop with `TELGRAM_BOT_ENABLE=false` without requiring `BOT_TOKEN`, `ALLOWED_USER_ID`, `DOWNLOAD_DIR`, or `TRANSMISSION_REMOTE` (`FR-004`), and keeps `/api/telegram/status` returning `{"running": false}` (`FR-005`).
- **Alternatives considered**:
  - Skipping `modules/telegram_bot.py` in `app.py`: Rejected because `app.py` would lose `/api/telegram/status` visibility and couple core `app.py` discovery to a single module's env var.
