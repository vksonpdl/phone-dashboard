# Quickstart & Validation Guide: Dynamic Future Schedule & Insert

## Automated Validation Commands
1. **JavaScript Syntax Check**:
   ```powershell
   node --check static/finance-status.js
   ```
2. **Vehicle Loan & UI Tests**:
   ```powershell
   C:\Users\vkson\AppData\Local\Python\bin\python.exe -m unittest tests/test_vehicle_loan.py -v
   ```
   Expected: All tests pass, verifying:
   - Dynamic schedule generates reducing-balance `Pending` / `Future Payment` rows with `YYYY-MM-10` dates
   - Final partial installment has reduced `emiAmount = remainingPrincipal + finalMonthInterest`
   - Only index `0` projected row has `isFirstProjected === true`
   - Prepayments (`null` / `0` interest) do not shift the anchor month
