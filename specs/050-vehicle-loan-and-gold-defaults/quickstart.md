# Quickstart Validation Guide: Vehicle Loan & Gold Modal Defaults

## Automated Validation

```powershell
C:\Users\vkson\AppData\Local\Python\pythoncore-3.15-64\python.exe -m unittest tests.test_vehicle_loan tests.test_finance_status_ui tests.test_finance_auth tests.test_gold_purchase -v
```

## Manual UI Verification

1. Open `/finance` while authenticated and switch to **Vehicle Loan**: verify all 10 fields display in the Loan Summary Table, click **Edit** to update via modal + confirmation, and verify no Delete button exists.
2. Switch to **Gold Purchase** and click **+ Add Gold Purchase**: verify **Purchase Date** is pre-filled with today's local date (`YYYY-MM-DD`) and **Purchase Amount** is pre-filled with `12000`; type a Gold Rate (e.g., `7500`) and verify **Weight (g)** previews `1.6000 g` immediately.
