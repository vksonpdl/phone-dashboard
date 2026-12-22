# Bug Fix: Vehicle Loan Pending Section Calculation & Tolerance Issues

- **Slug**: `vehicle-loan-pending-calc`
- **Fixed**: 2026-12-22T20:13:00+05:30
- **Assessment**: ./assessment.md
- **Status**: applied

## Summary

Updated `parseNumericValue`, `extractLatestAnnualRate`, and `computeVehicleLoanMetrics` in `static/finance-status.js` to strip `%` alongside `₹`, `,`, and whitespace, enforce a `0.005` (1 paisa) amortization loop tolerance, round `pendingInterest` to 2 decimal places before computing `pendingTotal`, and return `null` pending metrics when EMI cannot cover monthly interest. Added Node-backed JS unit test coverage in `tests/test_vehicle_loan.py`.

## Changes

| File | Change | Notes |
|------|--------|-------|
| `static/finance-status.js` | modified | Updated `parseNumericValue`, `extractLatestAnnualRate`, and `computeVehicleLoanMetrics` |
| `tests/test_vehicle_loan.py` | added test | Added `test_vehicle_loan_pending_calculation_js` exercising JS parsing and amortization logic |

## Diff Highlights (optional)

```javascript
const cleaned = String(val).replace(/[₹,%\s]/g, "").trim();
```

```javascript
while (balance > 0.005 && pendingTx < 600) {
  const monthInterest = balance * rMonthly;
  if (monthlyEmi <= monthInterest) {
    return {
      completedPrincipal,
      completedInterest,
      completedTotal,
      completedTx,
      pendingPrincipal,
      pendingInterest: null,
      pendingTotal: null,
      pendingTx: null,
      warning: `Monthly EMI (₹${fmtCurrency(monthlyEmi)}) is less than or equal to monthly interest (₹${fmtCurrency(monthInterest)}) at ${annualRate}% p.a.; remaining tenure cannot converge.`,
    };
  }
  ...
}
const roundedPendingInterest = Math.round(pendingInterest * 100) / 100;
const pendingTotal = Math.round((pendingPrincipal + roundedPendingInterest) * 100) / 100;
```

## Tests Added or Updated

- `tests/test_vehicle_loan.py::TestVehicleLoanApi::test_vehicle_loan_pending_calculation_js` — Verifies `parseNumericValue` (`₹`, `,`, `%`, invalid rejection), `extractLatestAnnualRate` (`"8.5%, 8.75, 9.10%"` -> `9.1`), zero-pending payoff, `<= 0.005` sub-paisa tolerance, 2-decimal rounding of `pendingInterest` and `pendingTotal`, and `null` pending metrics on non-converging EMI.

## Local Verification

- Commands run: `node --check static/finance-status.js` → exited 0 (syntax valid)
- Commands run: `C:\Users\vkson\AppData\Local\Python\bin\python.exe -m unittest tests/test_vehicle_loan.py -v` → Ran 5 tests in 1.961s (`OK`)

## Deviations from Assessment

None.

## Follow-ups

- Run `/speckit-bug-test slug=vehicle-loan-pending-calc` to complete end-to-end verification and record the verification report.
