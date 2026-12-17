# Message Contract: Telegram `/deviceinfo` Response

**Command**: `/deviceinfo` or `Get Device Info` button (`format_device_info()` in `modules/telegram_bot.py`)

## Added Section

```text
🌐 *Dashboard URLs:*
• Device Monitor: http://<CurrentIP>:8080
• Finance Status Tracker: http://<CurrentIP>:8080/finance-status
```

Fallback when `<CurrentIP>` is `"N/A"` or empty:

```text
🌐 *Dashboard URLs:*
• Unavailable (no active IPv4 address)
```
