# Data Model: Vehicle Loan Projected Last EMI Date

No backend database tables or API payloads are modified.

## Client-Side Derived Field

- **`pendingLastEmiDate`** (returned on `computeVehicleLoanMetrics(loan, payments)`):
  - `null` when `pendingTx == null` or `pendingTx <= 0` or no anchor date is available.
  - `"YYYY-MM-10"` string when `pendingTx > 0` and an anchor `YYYY-MM` is resolved.
- **Anchor Resolution**:
  1. Max `paymentDate` (`YYYY-MM`) across `payments` where `status === "Completed"` and `interestPayment` is present, numeric, and `> 0`.
  2. Fallback: `(loan.firstInstallmentDate YYYY-MM) - 1 month` when `loan.firstInstallmentDate` matches `YYYY-MM`.
- **UI Rendering (`#vl-pend-tx`)**:
  - `pendingTx == null` → `"--"`
  - `pendingTx === 0` → `"0"`
  - `pendingTx > 0 && pendingLastEmiDate` → `` `${pendingTx} (Last EMI: ${pendingLastEmiDate})` ``
  - `pendingTx > 0 && !pendingLastEmiDate` → `String(pendingTx)`
