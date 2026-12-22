# Bug Assessment: Vehicle Loan Pending Section Calculation & Tolerance Issues

- **Slug**: `vehicle-loan-pending-calc`
- **Created**: 2026-12-22T20:12:00+05:30
- **Source**: pasted text
- **Verdict**: valid
- **Severity**: medium

## Report (verbatim or summarized)

Fix the calculation logic in the Pending section of Vehicle Loan Details (Loan Summary Section 2) in the Finance Status Tracker of the Patoli MotoHub Flask application so all four pending fields (`Pending Principal Payment`, `Pending Interest Payment`, `Pending Total`, `Pending Transactions`) compute and display accurate numbers whenever the loan summary or payment history loads or changes:
- Strip currency symbols (`₹`), whitespace, `%` signs, and thousands commas (`,`) before converting numeric inputs to floats.
- For `Interest Rate (p.a.)`, split on commas, trim whitespace, strip trailing `%`, and parse the last (latest) non-empty numeric value as `latestAnnualRate`.
- Compute `Completed Principal Payment` strictly as the numeric sum of `principal_payment` across Loan Payment History entries where `status === "Completed"`.
- Compute `pendingPrincipal = Math.max(0, sanctionAmount - completedPrincipal)`.
- If `pendingPrincipal <= 0`, set `pendingTransactions = 0` and `pendingInterest = 0`.
- If `pendingPrincipal > 0`, run a month-by-month reducing-balance amortization loop while `remainingPrincipal > 0.005` (1 paisa/cent tolerance to avoid floating-point rounding ghost installments), capping at 600 months and guarding against non-amortizing inputs (`monthlyEmi <= 0` or `monthlyEmi <= remainingPrincipal * monthlyRate`).
- Round `Pending Interest Payment` to 2 decimal places (`Math.round(totalPendingInterest * 100) / 100`) and compute `pendingTotal = pendingPrincipal + pendingInterest`.
- Ensure live synchronization on initial load and after editing Vehicle Loan Details or adding/editing/deleting Loan Payment History records.

## Symptom

In `static/finance-status.js`, `parseNumericValue()` and `computeVehicleLoanMetrics()` exhibit edge-case calculation discrepancies:
1. `parseNumericValue()` strips `[₹,\s]` but does not strip `%`, causing percentage-formatted strings passed to it to return `NaN`.
2. The reducing-balance amortization loop uses `balance > 1e-6` instead of `balance > 0.005` (1 paisa tolerance), which can produce an extra floating-point "ghost" installment in `Pending Transactions`.
3. `pendingInterest` is not rounded to 2 decimal places before computing `pendingTotal = pendingPrincipal + pendingInterest`, which can cause a 1-paisa display mismatch between `Pending Principal + Pending Interest` and `Pending Total`.
4. When `monthlyEmi <= monthInterest` (non-amortizing loan), the loop breaks and returns `pendingInterest: 0, pendingTotal: pendingPrincipal, pendingTx: 0` instead of `null` alongside the warning, which displays misleading zeros instead of `--`.

Expected behavior: All inputs strip `₹`, `,`, `%`, and whitespace cleanly; the amortization loop stops at `remainingPrincipal <= 0.005`; `pendingInterest` is rounded to 2 decimal places before computing `pendingTotal`; non-amortizing loans display `--` with the warning banner; and all 4 Pending fields update immediately on every load and mutation.

## Reproduction

1. Open the Finance Status Tracker and navigate to the **Vehicle Loan** tab.
2. Enter or store Vehicle Loan details where the remaining principal after a near-exact payoff leaves a sub-paisa floating-point remainder (e.g., `<= 0.005` and `> 1e-6`), or where `totalPendingInterest` has fractional paise (e.g., `12345.674` vs `12345.676`).
3. Observe `Pending Transactions` counting an extra ghost installment or `Pending Total` differing by `₹0.01` from the sum of the displayed `Pending Principal Payment` and `Pending Interest Payment`.
4. Alternatively, set `Monthly EMI` below `remainingPrincipal * monthlyRate` and observe `0` displayed for `Pending Transactions` and `₹0.00` for `Pending Interest Payment` despite the non-convergence warning.

## Suspected Code Paths

- `static/finance-status.js:2480-2487` — `parseNumericValue(val)` only strips `/[₹,\s]/g` and does not strip `%`.
- `static/finance-status.js:2489-2497` — `extractLatestAnnualRate(rateVal)` uses `parseFloat(p.replace(/%/g, "").trim())`, which would accept partial numeric strings like `"8.5abc"` instead of rejecting non-numeric tokens via `parseNumericValue`.
- `static/finance-status.js:2499-2592` — `computeVehicleLoanMetrics(loan, payments)`:
  - Loop condition `while (balance > 1e-6 && pendingTx < 600)` (line 2558) instead of `balance > 0.005`.
  - Non-amortizing guard (`monthlyEmi <= monthInterest`, lines 2560-2563) breaks out of the loop and returns `0` for `pendingInterest` and `pendingTx` instead of `null`.
  - Return object (lines 2579-2589) does not round `pendingInterest` to 2 decimal places (`Math.round(pendingInterest * 100) / 100`) before computing `pendingTotal = pendingPrincipal + pendingInterest`.
- `static/finance-status.js:2594-2614` — `renderVehicleLoanSummaryMetrics()` formats `pendingPrincipal`, `pendingInterest`, `pendingTotal`, and `pendingTx` and sets/clears `vlPendWarningEl`.
- `static/finance-status.js:2699-2701`, `2805-2812`, `2819-2840`, `2952` — Live refresh hooks calling `renderVehicleLoanPayments()` / `renderVehicleLoan()` / `loadVehicleLoan()` on load and mutations.

## Root Cause Hypothesis

Confidence: **high**.

The initial implementation of `computeVehicleLoanMetrics` in `static/finance-status.js` used a `1e-6` loop termination threshold, omitted 2-decimal rounding of `pendingInterest` prior to summing `pendingTotal`, left `%` out of `parseNumericValue`, and allowed the `monthlyEmi <= monthInterest` break path to fall through to the numeric return object (`0` interest / `0` transactions) instead of returning `null` metrics with the warning message.

## Proposed Remediation

**Preferred**: Update `static/finance-status.js` as follows:
1. Update `parseNumericValue(val)` to strip `%` in addition to `₹`, `,`, and whitespace (`String(val).replace(/[₹,%\s]/g, "").trim()`).
2. Update `extractLatestAnnualRate(rateVal)` to split on `,`, strip `%` and whitespace, and parse each segment with `parseNumericValue` (ensuring strictly valid numeric tokens), returning the last positive finite number (or `null`).
3. Update `computeVehicleLoanMetrics(loan, payments)`:
   - Change the amortization loop condition from `balance > 1e-6` to `balance > 0.005` (1 paisa tolerance).
   - When `monthlyEmi <= monthInterest`, return `pendingInterest: null`, `pendingTotal: null`, `pendingTx: null`, and `warning` immediately instead of falling through with `0`.
   - Round `pendingInterest = Math.round(totalPendingInterest * 100) / 100` before computing `pendingTotal = pendingPrincipal + pendingInterest` (also rounded cleanly to 2 decimal places or summed from 2-decimal `pendingPrincipal` + `pendingInterest`).
4. Verify all mutation call sites (`loadVehicleLoan`, `renderVehicleLoan`, `renderVehicleLoanPayments`, payment add/edit/delete handlers, and vehicle loan edit submit) trigger `renderVehicleLoanSummaryMetrics()` cleanly.

**Files likely to change**:
- `static/finance-status.js`
- `tests/test_vehicle_loan.py` (add Node/JS or unit verification tests covering `parseNumericValue`, `extractLatestAnnualRate`, `computeVehicleLoanMetrics` rounding, `0.005` tolerance, non-amortizing guard, and zero-pending behavior)

**Tests to add or update**:
- Verify `parseNumericValue` handles `"₹8,50,000"`, `"18,500"`, `"9.10%"`, and rejects invalid strings.
- Verify `extractLatestAnnualRate("8.5%, 9.10%")` returns `9.1`.
- Verify `computeVehicleLoanMetrics` returns `pendingTx = 0, pendingInterest = 0, pendingTotal = 0` when `completedPrincipal >= sanctionAmount`.
- Verify `computeVehicleLoanMetrics` stops at `balance <= 0.005` without ghost installments, rounds `pendingInterest` to 2 decimal places, and sets `pendingTotal = pendingPrincipal + pendingInterest`.
- Verify non-amortizing EMI (`monthlyEmi <= balance * rMonthly`) returns `null` pending metrics with a clear warning message.

## Risks & Considerations

- Rounding `pendingInterest` to 2 decimal places may shift displayed `Pending Interest` / `Pending Total` by at most `₹0.01` compared to unrounded summation, which is the intended fix so displayed `Pending Principal + Pending Interest === Pending Total`.
- Changing `1e-6` to `0.005` prevents ghost installments from floating-point drift; any genuine sub-half-paisa remainder is negligible in INR currency.

## Open Questions

- None.
