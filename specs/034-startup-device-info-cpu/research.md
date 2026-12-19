# Research: Device Info CPU Usage & Startup Telegram Notification

## 1. Shared Device Info Enhancement
- **Decision**: Add `"cpu_percent": get_cpu_percent()` to `get_device()` in `modules/system_info.py`, and render `⚙️ *CPU:*` (`• Usage: \`<pct>%\`` or `N/A`) in `format_device_info()` in `modules/telegram_bot.py`.
- **Rationale**: Ensures both `/api/system` (`device.cpu_percent` + `cpu.percent`) and Telegram `/deviceinfo` + startup notifications reflect live CPU usage with safe `"N/A"`/`null` fallback.

## 2. Fault-Tolerant Startup Notification
- **Decision**: Add `send_startup_device_info()` in `modules/telegram_bot.py` called in `app.py` (`if __name__ == "__main__":`) after `start_battery_monitor()` and `start_system_monitor()`, wrapped in `try/except Exception` with `logger.exception(...)`.
- **Rationale**: Guarantees startup proceeds even if Telegram is unreachable and sends zero messages when `TELGRAM_BOT_ENABLE=false`.
