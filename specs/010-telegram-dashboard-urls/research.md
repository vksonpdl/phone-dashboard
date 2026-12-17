# Research: Telegram Device Info Dashboard URLs

**Feature**: `010-telegram-dashboard-urls` | **Date**: 2026-12-17

## Decisions

### 1. Deriving Dashboard URLs in `format_device_info()`
- **Decision**: Reuse `ipv4 = dev.get("phone_ip", {}).get("ipv4", "N/A")` already fetched in `format_device_info()` inside `modules/telegram_bot.py` to append a **Dashboard URLs** section (`http://{ipv4}:8080` and `http://{ipv4}:8080/finance-status`), or an unavailable notice if `ipv4` is empty or `"N/A"`.
- **Rationale**: Zero extra network/OS calls, avoids emitting broken `http://N/A:8080` links (`FR-003`), and keeps all device info formatting in one place.
- **Alternatives considered**:
  - Re-querying `get_phone_ip()` separately: Rejected as redundant.
