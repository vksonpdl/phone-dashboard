# Quickstart: Device Info CPU Usage & Startup Telegram Notification

## Runtime Verification
1. With `TELGRAM_BOT_ENABLE=true`, start `python app.py`.
2. Verify `ALLOWED_USER_ID` receives a Telegram message stating the application has started followed by the full Device Info summary including CPU usage.
3. With `TELGRAM_BOT_ENABLE=false`, start `python app.py` and verify zero Telegram startup messages are sent.

## Unit Tests
```powershell
python -m unittest tests.test_system_info tests.test_telegram_bot -v
```
