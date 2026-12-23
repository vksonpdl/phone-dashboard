# Feature Specification: Vehicle Loan Dynamic Future Schedule & One-Click Insert

**Feature Branch**: `057-vehicle-loan-future-schedule`  
**Created**: 2026-12-23  
**Status**: Draft  
**Input**: User description: "Enhance the Loan Payment History table on the Vehicle Loan tab of the Finance Status Tracker in the Patoli MotoHub Flask application to dynamically generate and display the upcoming amortization schedule (without persisting future rows to the database) alongside a one-click Insert workflow for recording the next due EMI."

**Access Control Classification**: Login Required: Yes (resides inside the existing protected Finance Status Tracker UI and uses existing secured `/api/v1/finance/vehicle-loan/payments` endpoint).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Dynamically Display Projected Future Amortization Schedule (Priority: P1)

As an authenticated user viewing the Vehicle Loan tab, I want the Loan Payment History table to automatically generate and display all remaining future monthly installments in memory (without saving them to the database), so I can inspect the exact upcoming payment dates, EMI amounts, principal/interest splits, and final payoff installment.

**Why this priority**: Gives full month-by-month visibility into the remaining loan amortization schedule based on current Loan Details and Completed payments.

**Independent Test**: Load the Vehicle Loan tab with valid Loan Details and Completed payments, verify future rows appear chronologically with `Status = Pending` and `Notes = Future Payment`, `Payment Date` on the `10`th of each consecutive month after the latest completed interest-bearing EMI, fixed Monthly EMI (with a smaller final payoff installment if applicable), and accurate reducing-balance Principal/Interest splits.

**Acceptance Scenarios**:

1. **Given** valid Loan Details (`sanctionAmount`, `monthlyEmi`, `interestRate`) and `pendingPrincipal > 0`, **When** the Loan Payment History table renders, **Then** remaining future installments are generated in memory only (not persisted to the database) and displayed with `Status = Pending`, `Notes = Future Payment`, and `Payment Date` formatted as `YYYY-MM-10` for each consecutive month following the anchor month.
2. **Given** a `Completed` payment record with `null`, empty, `undefined`, or `0` `Interest Payment` (a pure principal-only prepayment), **When** determining the anchor month for future schedule dates, **Then** that prepayment reduces `remainingPrincipal` but does not shift the monthly EMI cycle anchor.
3. **Given** the final remaining balance plus final month interest is less than a full Monthly EMI, **When** generating the final projected row, **Then** its `EMI Amount` equals `remainingPrincipal + finalMonthInterest` (lower than the regular Monthly EMI) and `remainingPrincipal` reaches `0`.

---

### User Story 2 - One-Click Insert Button on Next Due Installment Only (Priority: P2)

As a user ready to record my next due EMI, I want an **Insert** button shown exclusively on the very first dynamically generated future row (and no action buttons on subsequent projected rows), so I can record the next due installment with one click without accidentally inserting out-of-order future months.

**Why this priority**: Prevents accidental out-of-order entries while keeping persisted rows' Edit/Delete controls intact.

**Independent Test**: Inspect the Actions column of the Loan Payment History table and verify persisted rows have Edit/Delete, the first projected row has only Insert, and all subsequent projected rows have no action buttons.

**Acceptance Scenarios**:

1. **Given** the Loan Payment History table contains persisted rows and multiple dynamically generated future rows, **When** inspecting the Actions column, **Then** persisted rows show `Edit` and `Delete`, the first projected row shows `Insert`, and all subsequent projected rows render no action buttons.

---

### User Story 3 - Insert Review Pop-Up Modal & Live Schedule Regeneration (Priority: P3)

As a user clicking **Insert** on the next due installment, I want the Loan Payment Details pop-up modal to open pre-populated with that row's calculated figures—defaulting `Status` to `Completed` and clearing `Notes`—so I can review or edit any field before saving and see the Loan Summary and remaining future schedule update immediately.

**Why this priority**: Completes the end-to-end monthly EMI recording workflow in one click while keeping all fields editable and encrypted at rest on save.

**Independent Test**: Click `Insert` on the first projected row, confirm the modal pre-fills `Payment Date`, `EMI Amount`, `Principal Payment`, `Interest Payment`, sets `Status = Completed`, clears `Notes`, allows editing EMI/Principal/Interest/Status/Notes, and on save persists via `/api/v1/finance/vehicle-loan/payments`, updates Loan Summary, and advances `Insert` to the new next installment.

**Acceptance Scenarios**:

1. **Given** the user clicks **Insert** on the first projected row, **When** the Loan Payment Details modal opens, **Then** `Payment Date`, `EMI Amount`, `Principal Payment`, and `Interest Payment` are pre-populated from the projected row, `Status` defaults to `Completed`, and `Notes` is cleared (empty).
2. **Given** the Insert Review modal is open, **When** the user edits `EMI Amount` or `Principal Payment`, **Then** `Interest Payment` auto-recalculates as `max(0, EMI - Principal)` while still permitting manual edits to `Interest Payment`, `Status`, and `Notes`.
3. **Given** the user confirms and saves the modal, **When** the `POST /api/v1/finance/vehicle-loan/payments` request succeeds, **Then** the payment is persisted encrypted at rest, the Loan Summary (Completed and Pending) refreshes, and the dynamic future schedule regenerates so `Insert` moves to the next due installment.

---

### Edge Cases

- What happens when `Pending Principal Payment == 0` (loan fully paid off)? Zero future rows are generated; only persisted rows appear.
- What happens when `Monthly EMI <= remainingPrincipal * monthlyRate` (non-converging EMI)? Future schedule generation stops cleanly without an infinite loop.
- What happens when the user clicks a column header to sort the table? Both persisted and projected rows remain sortable via existing type-aware sorting, and the `Insert` button remains attached exclusively to the first projected installment regardless of sort order.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The frontend MUST dynamically generate remaining projected monthly installments in memory from `remainingPrincipal = max(0, sanctionAmount - completedPrincipal)`, `monthlyEmi`, `latestAnnualRate`, and the resolved anchor `YYYY-MM` without persisting projected rows to the database.
- **FR-002**: Projected rows MUST use `Payment Date = YYYY-MM-10` starting 1 month after the latest `Completed` payment with `interestPayment > 0` (or `firstInstallmentDate - 1 month` fallback if none), `Status = "Pending"`, `Notes = "Future Payment"`, reducing-balance `Interest Payment = round(balance * monthlyRate, 2)`, `Principal Payment = round(min(balance, monthlyEmi - interest), 2)`, and `EMI Amount = monthlyEmi` (or `round(principal + interest, 2)` on the final partial installment).
- **FR-003**: In the Loan Payment History table, persisted rows MUST retain `Edit` and `Delete` buttons, ONLY the first projected row MUST render an `Insert` button, and all subsequent projected rows MUST render no action buttons.
- **FR-004**: Clicking `Insert` MUST open the Loan Payment Details modal in create mode (`POST /api/v1/finance/vehicle-loan/payments`) pre-populated with the projected row's `Payment Date`, `EMI Amount`, `Principal Payment`, and `Interest Payment`, with `Status` set to `"Completed"` and `Notes` set to `""`.
- **FR-005**: All modal fields (`Payment Date`, `EMI Amount`, `Principal Payment`, `Interest Payment`, `Status`, `Notes`) MUST remain editable with existing auto-interest calculation on EMI/Principal input, and saving MUST refresh Loan Summary and regenerate the dynamic future schedule.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Remaining projected installments appear chronologically in Loan Payment History with `Pending` status, `Future Payment` notes, `YYYY-MM-10` dates, and accurate reducing-balance EMI/Principal/Interest splits without being stored in the database.
- **SC-002**: Only the first projected row displays an `Insert` button; subsequent projected rows display zero action buttons.
- **SC-003**: Clicking `Insert` pre-fills the review modal with `Status = Completed` and empty `Notes`, and saving persists the record, updates Loan Summary, and advances the `Insert` button to the next due installment.

## Assumptions

- Existing backend endpoint `POST /api/v1/finance/vehicle-loan/payments` and Fernet encryption require no backend changes.
- Pure principal-only prepayments (`Completed` with `null`, `""`, `undefined`, or `0` `interestPayment`) are excluded from the anchor `YYYY-MM` selection, matching `056-vehicle-loan-last-emi-date`.
