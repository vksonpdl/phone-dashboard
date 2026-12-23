# Feature Specification: Vehicle Loan Projected Last EMI Date in Pending Transactions

**Feature Branch**: `056-vehicle-loan-last-emi-date`  
**Created**: 2026-12-23  
**Status**: Draft  
**Input**: User description: "Enhance the Transactions metric inside the Pending subsection of the Loan Summary card on the Vehicle Loan tab of the Finance Status Tracker in the Patoli MotoHub Flask application to display the projected Last EMI Date alongside the pending installment count."

**Access Control Classification**: Login Required: Yes (resides inside the existing protected Finance Status Tracker UI; no new public routes or unauthenticated endpoints introduced).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Display Projected Last EMI Date Alongside Pending Transactions (Priority: P1)

As an authenticated user viewing the Vehicle Loan tab, I want the **Transactions** field in the **Pending** subsection of Loan Summary to display both the pending installment count and the projected **Last EMI Date** (e.g., `48 (Last EMI: 2030-12-10)`), so I know immediately when my vehicle loan is scheduled to finish based on my latest regular EMI payment.

**Why this priority**: Directly answers "when will my loan finish?" in the Loan Summary card without requiring manual calendar math.

**Independent Test**: Load the Vehicle Loan tab with a sanction amount, monthly EMI, interest rate, and at least one Completed payment with non-zero interest, and verify the Pending `Transactions` value displays `<count> (Last EMI: YYYY-MM-10)`.

**Acceptance Scenarios**:

1. **Given** `Pending Transactions > 0` and at least one `Completed` payment with a valid non-null, positive `Interest Payment`, **When** the Loan Summary metrics render, **Then** the Pending `Transactions` field displays `<count> (Last EMI: YYYY-MM-10)` where `YYYY-MM` equals the max `Payment Date` (`YYYY-MM`) of matching Completed payments plus `Pending Transactions` months, with day fixed to `10`.
2. **Given** `Pending Transactions == 0`, **When** the Loan Summary metrics render, **Then** the Pending `Transactions` field displays `0` cleanly without appending a future EMI date.
3. **Given** adding `Pending Transactions` months crosses a year boundary (e.g., `2026-12` + `2` months), **When** computing the projected date, **Then** the year rolls forward accurately (`2027-02-10`).

---

### User Story 2 - Exclude Principal-Only Prepayments & Handle Fallback Anchor Dates (Priority: P2)

As a user who occasionally makes principal-only prepayments/part-payments, I want those prepayments excluded from the regular EMI anchor month calculation, and I want a clean fallback anchor when no regular Completed EMI payment exists yet, so my projected Last EMI Date never drifts by an extra month.

**Why this priority**: Ensures prepayments reduce remaining tenure (`Pending Transactions`) without falsely advancing the monthly EMI cycle anchor.

**Independent Test**: Add a `Completed` payment with `null`, empty, `undefined`, or `0` `Interest Payment` dated after the latest regular EMI payment, and verify the anchor `YYYY-MM` remains the latest regular EMI payment's month while `Pending Transactions` decreases from the principal reduction.

**Acceptance Scenarios**:

1. **Given** a `Completed` payment record has `Interest Payment` equal to `null`, `""`, `undefined`, or `0` (principal-only prepayment), **When** determining the anchor month, **Then** that record is excluded from the anchor date selection while still counting toward `Completed Principal Payment`.
2. **Given** zero `Completed` payment records have a valid positive `Interest Payment`, **When** `First Installment Date` is present on the Loan Summary, **Then** the anchor `YYYY-MM` falls back to `(First Installment Date month) - 1 month`, so `anchor + Pending Transactions` yields the expected final EMI month with day `10`; if neither is available, only the integer `Pending Transactions` count is displayed.

---

### User Story 3 - Real-Time Reactivity Across Loan and Payment Mutations (Priority: P3)

As a user editing Vehicle Loan Details or adding/editing/deleting Loan Payment History rows, I want the projected Last EMI Date to update immediately alongside the Pending count without reloading the page.

**Why this priority**: Keeps the Loan Summary synchronized in real time after every mutation.

**Independent Test**: Edit Loan Details (e.g., Interest Rate or Monthly EMI) or add/edit/delete a Loan Payment History record and verify `#vl-pend-tx` updates immediately.

**Acceptance Scenarios**:

1. **Given** the user edits Vehicle Loan Details or adds, edits (Payment Date, Interest Payment, or Status), or deletes a Loan Payment History record, **When** the mutation succeeds, **Then** `#vl-pend-tx` recalculates and updates immediately in the DOM without a full page reload.

---

### Edge Cases

- What happens when `Pending Transactions` is `null` (e.g., missing sanction amount/EMI/rate or non-converging EMI)? `#vl-pend-tx` displays `--` with no projected date.
- What happens when `First Installment Date` is `2026-01-10` and there are no Completed EMI records yet? `First Installment Date - 1 month` rolls back cleanly across January/December to `2025-12`, so `1` pending installment projects `2026-01-10`.
- What happens when `Payment Date` has a day other than `10` (e.g., `2026-03-14`)? Only `YYYY-MM` is extracted from the anchor date, and the projected Last EMI Date always uses `10` (`YYYY-MM-10`).

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: When `Pending Transactions > 0` and a valid anchor `YYYY-MM` can be determined, the Pending `Transactions` display (`#vl-pend-tx`) MUST render `<pendingTx> (Last EMI: YYYY-MM-10)`.
- **FR-002**: When `Pending Transactions === 0`, `#vl-pend-tx` MUST render `0` without appending any date.
- **FR-003**: When `Pending Transactions === null`, `#vl-pend-tx` MUST render `--`.
- **FR-004**: To determine the anchor `YYYY-MM`, the calculation MUST filter Loan Payment History for entries where `status === "Completed"` and `interestPayment` is present, numeric, and strictly positive (`!= null && !== "" && Number.isFinite(n) && n > 0`), select the maximum valid `paymentDate`, and extract its `YYYY-MM`.
- **FR-005**: If no matching `Completed` record with positive `interestPayment` exists, the calculation MUST fall back to `(First Installment Date YYYY-MM) - 1 month` if `firstInstallmentDate` is valid; if unavailable, omit the Last EMI Date and display only `<pendingTx>`.
- **FR-006**: Adding `Pending Transactions` months to the anchor `YYYY-MM` MUST roll year/month boundaries cleanly (`year * 12 + (month - 1) + pendingTx`) and always set day `DD` to `10` (`YYYY-MM-10`).
- **FR-007**: The projected Last EMI Date MUST recompute automatically on initial load and after every Vehicle Loan Details edit or Loan Payment History add/edit/delete.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Pending `Transactions` displays `<count> (Last EMI: YYYY-MM-10)` when `count > 0`, `0` when `count === 0`, and `--` when `count === null`.
- **SC-002**: Principal-only prepayments (`Completed` with `null`, empty, `undefined`, or `0` `Interest Payment`) do not advance the anchor `YYYY-MM`, while regular Completed EMIs advance it accurately across year boundaries.
- **SC-003**: Editing Vehicle Loan Details or adding/editing/deleting any payment row updates `#vl-pend-tx` immediately in real time.

## Assumptions

- Because the backend (`modules/vehicle_loan.py`) stores `interest_payment` as `NOT NULL` non-negative float, a pure principal-only prepayment entered via the UI/API has `interestPayment === 0`, whereas programmatic/legacy data might also have `null`, `""`, or `undefined`. Excluding non-positive/missing `interestPayment` (`!(n > 0)`) handles both cases cleanly while all regular EMIs on a positive-rate loan have `interestPayment > 0`.
