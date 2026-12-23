# Research: Vehicle Loan Projected Last EMI Date

## Decisions

### 1. Pure Integer Year/Month Arithmetic (Avoiding Timezone/DST Bugs)
- **Decision**: Parse `YYYY-MM` via regex `/^(\d{4})-(\d{2})/` and compute target year/month using total-months integer arithmetic:
  ```js
  const totalMonths = year * 12 + (month - 1) + offsetMonths;
  const outYear = Math.floor(totalMonths / 12);
  const outMonth = (totalMonths % 12) + 1;
  return `${outYear}-${String(outMonth).padStart(2, "0")}-10`;
  ```
- **Rationale**: Using `Date` objects for month addition is prone to day-of-month overflow (e.g., Jan 31 + 1 month -> Mar 3) and UTC/local timezone shifts. Pure `year * 12 + (month - 1)` arithmetic handles December -> January rollovers and `First Installment Date - 1 month` rollbacks deterministically.
- **Alternatives considered**: `Date.prototype.setMonth()` — rejected due to day-of-month overflow and timezone edge cases.

### 2. Prepayment Exclusion Criterion
- **Decision**: Filter `payments` for `p.status === "Completed"`, valid `YYYY-MM` in `p.paymentDate`, and `p.interestPayment !== null && p.interestPayment !== undefined && p.interestPayment !== ""` with `parseNumericValue(p.interestPayment) > 0`.
- **Rationale**: In `modules/vehicle_loan.py`, `interest_payment` is `NOT NULL` non-negative float, so principal-only prepayments entered in the UI/API have `interestPayment === 0`, while raw/external records may have `null`/`""`/`undefined`. Checking both non-null/non-empty AND `> 0` reliably excludes all principal-only prepayments.
