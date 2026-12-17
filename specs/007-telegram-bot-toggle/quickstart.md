# Quickstart Validation Guide: Telegram Bot Enable Flag

**Feature**: `007-telegram-bot-toggle` | **Date**: 2026-12-17

## Validation Scenarios

1. **Automated Unit Tests**:
   - Run `python -m unittest discover -s tests` (verifying `tests/test_telegram_bot.py` and existing tests).
2. **Laptop Mode (`TELGRAM_BOT_ENABLE=false`)**:
   - Unset `BOT_TOKEN`, `ALLOWED_USER_ID`, `DOWNLOAD_DIR`, `TRANSMISSION_REMOTE`.
   - Set `TELGRAM_BOT_ENABLE=false` and start `python app.py`.
   - Verify startup succeeds and `GET /api/telegram/status` returns `{"running": false, "enabled": false}`.
3. **Mobile Mode (Default)**:
   - Leave `TELGRAM_BOT_ENABLE` unset with Telegram credentials set.
   - Verify bot starts as before and `GET /api/telegram/status` returns `{"running": true, "enabled": true}`.
4. **Documentation Synchronization**:
   - Confirm `README.md`, `docs/features.md`, `docs/api.md`, and `docs/contributing.md` document `TELGRAM_BOT_ENABLE`.
