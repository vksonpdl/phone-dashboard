# Quickstart & Validation Guide: Vehicle Loan Refinements

## Prerequisites
- Python environment with project dependencies (`C:\Users\vkson\AppData\Local\Python\bin\python.exe`)
- Node.js installed (`node --check`)

## Automated Validation Commands
1. **JavaScript Syntax Check**:
   ```powershell
   node --check static/finance-status.js
   ```
   Expected: Exit code `0`.

2. **Vehicle Loan & UI Tests**:
   ```powershell
   C:\Users\vkson\AppData\Local\Python\bin\python.exe -m unittest tests/test_vehicle_loan.py tests/test_finance_status_ui.py -v
   ```
   Expected: All Vehicle Loan UI, Print button, label cleanup, modal field order, and auto-interest tests pass.

## Manual Print & Modal Verification
1. Open `/finance-status`, log in, and switch to the **Vehicle Loan** tab.
2. Confirm **Print** appears directly to the left of **Refresh**; click **Print** and verify the print preview shows only Loan Summary + Loan Payment History cleanly without navbars, action buttons, or modals.
3. Confirm Loan Summary Section 1 is titled **Loan Details** and both **Completed** and **Pending** subsections show **Principal Payment**, **Interest Payment**, **Total**, and **Transactions**.
4. Click **+ Add Loan Payment Details**, verify **Principal Payment** is above **Interest Payment**, enter `EMI Amount = 24765.50` and `Principal Payment = 16365.50`, and verify **Interest Payment** auto-fills `8400.00` (and can still be manually overridden).
