# Data Model: Vehicle Loan Print Action, Label Cleanup, and Payment Modal Auto-Interest

No backend database tables, columns, or API schemas are modified by this feature.

## Client-Side Form / UI State

### Loan Payment Details Modal (`#vl-pay-form`)
- **Field Order**:
  1. `Payment Date` (`#vl-pay-date`, `date`, required)
  2. `EMI Amount` (`#vl-pay-emi`, `number`, `step="0.01"`, `min="0.01"`, required)
  3. `Principal Payment` (`#vl-pay-principal`, `number`, `step="0.01"`, `min="0"`, required)
  4. `Interest Payment` (`#vl-pay-interest`, `number`, `step="0.01"`, `min="0"`, required, auto-computed on EMI/Principal `input`, manually editable)
  5. `Status` (`#vl-pay-status`, `select`: `Completed` | `Pending` | `Inprogress`, required)
  6. `Notes (optional)` (`#vl-pay-notes`, `textarea`)

- **Derived Calculation Rule**:
  - Trigger: `input` event on `#vl-pay-emi` or `#vl-pay-principal`
  - Formula: `interest = Math.max(0, emiAmount - principalPayment)` rounded to 2 decimal places (`toFixed(2)`) when `Number.isFinite(emiAmount) && emiAmount > 0 && Number.isFinite(principalPayment) && principalPayment >= 0`.
