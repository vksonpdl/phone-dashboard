# Quickstart: Battery Monitoring Alerts & Auto-Shutdown

## Prerequisites
- PostgreSQL configured for `/api/alerts` (and `API_KEY` if auth is enabled).
- `BOT_TOKEN` and `ALLOWED_USER_ID` configured (unless `TELGRAM_BOT_ENABLE=false`).

## Verifying with Unit Tests
```powershell
python -m unittest tests.test_battery_monitor -v
```
