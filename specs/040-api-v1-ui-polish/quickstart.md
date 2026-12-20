# Quickstart Validation Guide: API v1 Standardization & UI Polish

1. **Verify Zero Unversioned `/api/` References**:
   Search `modules/`, `static/`, and `tests/` for unversioned `/api/` paths (none should remain).
2. **Run Unit Tests**:
   ```powershell
   C:\Users\vkson\AppData\Local\Python\pythoncore-3.15-64\python.exe -m unittest tests.test_finance_auth tests.test_alerts tests.test_system_info tests.test_prompts tests.test_system_monitor tests.test_battery_monitor -v
   ```
3. **UI Verification**:
   - Open `/` → verify `🖥️ | Patoli MotoHub` in shared nav & header, and live summary strip (**Server Status**, **CPU & RAM**, **Battery**, **Triggered Alerts**).
   - Open `/finance-status` → verify `💰 | Finance Status Tracker` in shared nav & header.
