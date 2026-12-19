# Contract: Battery Monitoring Alerts (`modules/battery_monitor.py`)

## `dispatch_alert(alert_type, alert_message, persist_fn=None, notify_fn=None)`
- Independently calls:
  1. `persist_fn(alert_type, alert_message)` (default: `POST /api/alerts` with `X-API-Key` header if `API_KEY` is set). Logs exception on failure; does not raise.
  2. `notify_fn(alert_type, alert_message)` (default: sends Telegram message to `ALLOWED_USER_ID` if `telegram_bot.is_bot_enabled()` is `True`). Logs exception on failure; does not raise.
- Returns `{"persisted": bool, "notified": bool}`.

## `check_battery_and_alert(get_battery_fn=None, dispatch_fn=None, shutdown_fn=None, warn_threshold=35, shutdown_threshold=25)`
- Evaluates battery reading:
  - Ignores if `status == "Unknown"`, `is_charging` is `True`, or `level` is invalid.
  - If `level < shutdown_threshold`: calls `dispatch_fn("ERROR", ...)` and then unconditionally calls `shutdown_fn()`.
  - Else if `level < warn_threshold` and not `_warn_sent`: sets `_warn_sent = True` and calls `dispatch_fn("WARN", ...)` including current battery `%` and `25%` auto-shutdown warning.
  - Else if `level >= warn_threshold` or `is_charging`: resets `_warn_sent = False`.
