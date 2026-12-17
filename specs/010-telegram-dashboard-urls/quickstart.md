# Quickstart Validation Guide: Telegram Device Info Dashboard URLs

**Feature**: `010-telegram-dashboard-urls` | **Date**: 2026-12-17

## Validation Scenarios

1. **Automated Unit Tests**:
   - Run `python -m unittest discover -s tests` (verifying `tests/test_telegram_bot.py` tests `format_device_info()` with a valid IPv4 and with `"N/A"`).
2. **Telegram Verification**:
   - Send `/deviceinfo` or tap **Get Device Info** in Telegram and confirm both `http://<CurrentIP>:8080` and `http://<CurrentIP>:8080/finance-status` appear in the reply.
3. **Documentation Synchronization**:
   - Confirm `docs/features.md` notes the Dashboard URLs in `/deviceinfo`.
