# Data Model: Device Info CPU Usage & Startup Telegram Notification

No database changes.
- `modules/system_info.py:get_device()` adds `"cpu_percent": float | None`.
- `modules/telegram_bot.py:format_device_info()` adds a `CPU` section showing `{cpu_percent}%` or `N/A`.
