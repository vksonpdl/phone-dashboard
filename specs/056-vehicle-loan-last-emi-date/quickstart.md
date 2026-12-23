# Quickstart & Validation Guide: Projected Last EMI Date

## Automated Validation Commands
1. **JavaScript Syntax Check**:
   ```powershell
   node --check static/finance-status.js
   ```
2. **Vehicle Loan Unit & JS Calculation Tests**:
   ```powershell
   C:\Users\vkson\AppData\Local\Python\bin\python.exe -m unittest tests/test_vehicle_loan.py -v
   ```
   Expected: All tests pass, verifying:
   - Regular Completed EMI anchor selection (`YYYY-MM` + `pendingTx` months -> `YYYY-MM-10`)
   - Year boundary rollover (e.g., `2026-12` + 2 -> `2027-02-10`)
   - Exclusion of `Completed` payments with `null`, `""`, `undefined`, or `0` `interestPayment`
   - Fallback to `firstInstallmentDate - 1 month` when no regular Completed EMI exists
   - Clean `0` output when `pendingTx === 0`
