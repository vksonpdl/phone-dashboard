# Data Model: Telegram Device Info Dashboard URLs

**Feature**: `010-telegram-dashboard-urls` | **Date**: 2026-12-17

## Formatted Output Entity

- **Dashboard URLs Section** (appended to `format_device_info()`):
  - When `ipv4` is valid (`not in ("", "N/A", None)`):
    - `Device Monitor`: `http://<CurrentIP>:8080`
    - `Finance Status Tracker`: `http://<CurrentIP>:8080/finance-status`
  - When `ipv4` is unavailable:
    - `Unavailable (no active IPv4 address)`
