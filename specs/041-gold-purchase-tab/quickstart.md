# Quickstart Validation Guide: Gold Purchase Tab

1. **Run Unit Tests**:
   ```powershell
   C:\Users\vkson\AppData\Local\Python\pythoncore-3.15-64\python.exe -m unittest tests.test_gold_purchase tests.test_finance_status_ui tests.test_finance_auth -v
   ```
2. **Manual UI Flow**:
   - Sign in at `/login` and open `/finance-status`.
   - Click **Gold Purchase** (second tab, immediately after **Summary**).
   - Click **Edit** on **Scheme Summary**, fill all 4 fields, click **Save** → Confirm.
   - Add a purchase entry, verify `Weight (g)` auto-calculates from `Purchase Amount / Gold Rate`, test manual override, edit a row, and delete a row (verifying Confirm/Cancel popup on every mutation).
