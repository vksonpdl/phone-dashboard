# Quickstart Validation Guide: Triggered Alerts Tab & Auto-Refresh Countdown

## Verification Steps

1. **Run Unit Tests**:
   ```powershell
   C:\Users\vkson\AppData\Local\Python\pythoncore-3.15-64\python.exe -m unittest tests.test_alerts tests.test_system_info -v
   ```
   - Verify `test_alerts` confirms `Triggered Alerts` appears after `Telegram Actions`, `configured-alert-rules` is absent, `30s` (`30000`) is the default selected option, and `refresh-progress-bar` is present.

2. **Manual UI Check**:
   - Open `/` in a browser:
     - Confirm **Triggered Alerts** is the 5th tab (immediately after **Telegram Actions**) and has no **Configured Alert Rules** card.
     - Confirm **Auto-refresh** defaults to **30s** and the countdown progress bar animates smoothly from 100% to 0% and resets on refresh, manual `↻` click, or interval change, and clears when set to **Off**.
     - Toggle Light/Dark Mode to verify theme consistency.
