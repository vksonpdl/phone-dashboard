# Quickstart & Validation Guide: Budget Planner

## Automated Validation Commands
1. **JavaScript Syntax Check**:
   ```powershell
   node --check static/finance-status.js
   ```
2. **Budget Planner & UI Tests**:
   ```powershell
   C:\Users\vkson\AppData\Local\Python\bin\python.exe -m unittest tests/test_budget_planner.py tests/test_finance_status_ui.py -v
   ```
   Expected: All auth, Fernet encryption, validation, CRUD, Summary aggregation, and UI tests pass.
