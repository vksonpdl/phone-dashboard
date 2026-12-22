# Phase 0 Research: Vehicle Loan Summary & Payment Row CRUD

## Decisions

### 1. Supporting Comma-Separated `Interest Rate (p.a.)`
- **Decision**: Store `vehicle_loan_details.interest_rate` as `TEXT` (and run `ALTER TABLE vehicle_loan_details ALTER COLUMN interest_rate TYPE TEXT USING interest_rate::TEXT` in `_ensure_schema` when needed), accept either a positive number (`8.75`) or a comma-separated list of positive rates (`"8.5, 8.75, 9.0"` / `"8.5%, 9.0%"`) in `_validate_loan_payload`, and serialize single numbers as `float` or comma-separated strings as `str` (while `extractLatestAnnualRate()` in JS parses the last numeric token cleanly in all cases).
- **Rationale**: Preserves backwards compatibility with existing numeric API tests while enabling comma-separated rate history (`"8.5, 8.75, 9.0"`).

### 2. Fixed-EMI Reducing-Balance Amortization
- **Decision**: Implement `computeVehicleLoanMetrics(loan, payments)` in `static/finance-status.js` computing:
  - `Completed` sums strictly for `p.status === "Completed"`.
  - `pendingPrincipal = Math.max(0, sanctionAmount - completedPrincipal)`.
  - If `pendingPrincipal === 0`: `pendingTransactions = 0`, `pendingInterest = 0`.
  - Otherwise iterate month-by-month up to 600 months: if `monthlyEmi <= balance * rMonthly`, set warning flag (`emiTooLow = true`) and break safely; else `monthInterest = balance * rMonthly`, `principalComp = Math.min(balance, monthlyEmi - monthInterest)`, `pendingInterest += monthInterest`, `balance -= principalComp`, `pendingTransactions += 1`.
- **Rationale**: Matches exact final-month payoff without overestimating fractional-month interest and prevents infinite loops.
