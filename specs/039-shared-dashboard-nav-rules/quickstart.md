# Quickstart Validation Guide: Shared Dashboard Navigation Bar

1. **Run Unit Tests**:
   ```powershell
   C:\Users\vkson\AppData\Local\Python\pythoncore-3.15-64\python.exe -m unittest tests.test_finance_auth tests.test_alerts tests.test_system_info -v
   ```
2. **Verify Browser Flow**:
   - Open `/` while logged out → confirm **Patoli MotoHub** is active in the top navigation bar.
   - Click **Finance Status Tracker** → confirm redirect to `/login?next=/finance-status`, sign in, and confirm `/finance-status` loads with **Finance Status Tracker** active in the top navigation bar and **Logout** in the header.
   - Click **Patoli MotoHub** → confirm navigation back to `/`.
