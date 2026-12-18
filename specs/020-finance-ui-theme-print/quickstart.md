# Quickstart Validation: Finance UI Table, Theme Toggle & Print

## 1. Automated UI Tests

Run from repository root:
```powershell
python -m unittest discover -s tests
```
Expected: All tests pass, including `tests/test_finance_status_ui.py` asserting `#theme-toggle-btn`, `#print-summary-btn`, `#print-updater-btn`, `#print-config-btn`, and tabular `#updater-allowed-mappings`.

## 2. Visual & Interactive Verification

1. Open `http://localhost:8080/finance-status`:
   - Toggle Dark/Light mode via `#theme-toggle-btn` across all 3 tabs and reload to verify persistence.
2. On **Finance Summary Updater**:
   - Confirm **"Allowed Type of Fund - Asset Class / Type mapping"** renders as a clean table above **Add New Record**.
3. On each tab (**Summary**, **Finance Summary Updater**, **Config Mapping**):
   - Confirm **Print** sits immediately to the left of **Refresh**, click it, and verify the print preview shows a clean, high-contrast light report without navigation tabs, toggle, or action buttons.
