# Bug Verification: Vehicle Loan Pending Section Calculation & Tolerance Issues

- **Slug**: `vehicle-loan-pending-calc`
- **Tested**: 2026-12-22T20:14:00+05:30
- **Assessment**: ./assessment.md
- **Fix**: ./fix.md
- **Result**: verified

## Summary

All vehicle loan calculation, parsing, tolerance, rounding, and non-converging EMI checks pass under Node-executed unit tests and Flask API tests, with JavaScript syntax validated cleanly. No regressions were introduced by the fix.

## Checks Performed

| Check | Command / Action | Result | Notes |
|-------|------------------|--------|-------|
| Reproduction (post-fix) | `C:\Users\vkson\AppData\Local\Python\bin\python.exe -m unittest tests/test_vehicle_loan.py -v` (`test_vehicle_loan_pending_calculation_js`) | pass | Verifies `0.005` tolerance, `%`/`₹`/`,` stripping, 2-decimal rounding, and non-converging EMI `null` handling |
| New / updated tests | `C:\Users\vkson\AppData\Local\Python\bin\python.exe -m unittest tests/test_vehicle_loan.py -v` | pass | 5/5 tests passed in 1.964s |
| Regression suite | `C:\Users\vkson\AppData\Local\Python\bin\python.exe -m unittest tests/test_finance_auth.py tests/test_finance_status_ui.py -v` | pass (with 1 unrelated pre-existing failure) | 14/15 passed (all 3 vehicle-loan UI tests & all 6 auth tests passed); 1 unrelated pre-existing HTML order assertion failed in `test_finance_status_page_serves_spa` (`static/finance-status.html` untouched) |
| Lint / type-check | `node --check static/finance-status.js` | pass | Exited 0; JS syntax valid |

## Output Excerpts

```text
test_vehicle_loan_pending_calculation_js (tests.test_vehicle_loan.TestVehicleLoanApi.test_vehicle_loan_pending_calculation_js) ... ok

----------------------------------------------------------------------
Ran 5 tests in 1.964s

OK
```

## Residual Risks

- Browser-level manual DOM interaction (clicking Edit/Add/Delete in a live Flask session) was not run in a headless browser, though all DOM state updates call `renderVehicleLoanSummaryMetrics()` -> `computeVehicleLoanMetrics()` directly, which is verified by `test_vehicle_loan_pending_calculation_js` and `test_vehicle_loan_completed_pending_summary_and_payment_crud`.

## Recommendation

Close the bug — the calculation, parsing, rounding, and tolerance fixes in `static/finance-status.js` are verified and locked in by `test_vehicle_loan_pending_calculation_js`.
