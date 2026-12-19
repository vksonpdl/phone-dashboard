# Quickstart Validation Guide: Telegram Actions Tab & Cloudflared Cleanup

## Prerequisites
- Python 3.x virtual environment / interpreter (`C:\Users\vkson\AppData\Local\Python\pythoncore-3.15-64\python.exe`)

## Verification Steps

1. **Verify Cloudflared Removal**:
   - Confirm `modules/cloudflared_tunnel.py` and `tests/test_cloudflared_tunnel.py` no longer exist.
   - Search active code, UI, and docs (`modules/`, `static/`, `tests/`, `docs/`, `README.md`) for `cloudflared` and confirm 0 matches.

2. **Run Unit Test Suite**:
   ```powershell
   C:\Users\vkson\AppData\Local\Python\pythoncore-3.15-64\python.exe -m unittest tests.test_alerts tests.test_telegram_bot tests.test_system_monitor tests.test_system_info -v
   ```
   - Verify `test_alerts` confirms `Telegram Actions` tab presence and absence of `Cloudflared Start/Stop Failures`.
   - Verify `test_telegram_bot` confirms `main_menu_keyboard()` no longer includes `Start cloudflared` or `Stop cloudflared`.

3. **Manual UI / Theme Check**:
   - Open `/` in a browser (or inspect served HTML), click **Telegram Actions**, verify both **Bot Commands / Interactive Actions** and **Automated Outbound Alerts & Notifications** sections plus the maintenance note render cleanly in both Light Mode and Dark Mode.
