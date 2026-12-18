# Quickstart: Theme Toggle Consistency & Alerts Header Rename

## Browser Verification
1. Open `http://localhost:8080/` (**Patoli MotoHub-dashboard**) and click the **Alerts** tab: confirm the timestamp column header displays **GENERATED AT** and sorts cleanly.
2. Toggle Dark/Light mode via the header button (`🌙 Dark` / `☀️ Light`).
3. Open `http://localhost:8080/finance-status` (**Finance Status Tracker**): confirm the header toggle button matches in placement, styling, and `🌙 Dark` / `☀️ Light` label, and preserves the selected theme.

## Unit Tests
```powershell
python -m unittest tests.test_alerts tests.test_finance_status_ui -v
```
