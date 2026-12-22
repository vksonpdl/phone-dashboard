# Feature Specification: Loan Summary Subsections & Pending Recalculation Fix

**Feature Branch**: `054-vehicle-loan-sections-and-recalc`

**Created**: 2026-12-22

**Status**: Draft

**Access-Control Classification**: `Login Required: Yes` (Protected Finance Status Tracker Vehicle Loan tab; frontend layout and calculation fix only)

**Input**: User description: "Enhance the Loan Summary section inside the Vehicle Loan tab of the Finance Status Tracker in the Patoli MotoHub Flask application by visually separating stored loan terms from calculated payment progress into two distinct subsections, scoping the Edit action strictly to the stored loan details, and fixing the live recalculation bug in the Pending summary section whenever Loan Payment History records change."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Visually Separated Stored vs. Calculated Subsections (Priority: P1)

As a Finance Status Tracker user viewing the **Vehicle Loan** tab, I want the **Loan Summary** card clearly divided by a themed horizontal separator (`<hr>`) into **Section 1 — Stored Loan Details** (with the **Edit** button scoped strictly to Section 1's header) and **Section 2 — Calculated Payment Breakdown** (read-only Completed & Pending grids with no edit/delete controls), so it is immediately clear which fields are editable stored terms vs. auto-calculated metrics.

**Why this priority**: Prevents user confusion over which fields are editable and keeps the Loan Summary card structured cleanly.

**Independent Test**: Open `/finance` -> **Vehicle Loan**, verify `<hr class="loan-summary-divider">` separates `#vehicle-loan-grid` (Section 1, with `#vehicle-loan-edit-btn` in Section 1's header) from `#vehicle-loan-calculated-section` (Section 2, containing Completed & Pending grids with zero Edit/Delete buttons).

**Acceptance Scenarios**:

1. **Given** an authenticated user is on the Vehicle Loan tab, **When** viewing the Loan Summary card, **Then** a visible horizontal divider separates Section 1 (Stored Loan Details with the 10 stored fields and Edit button) from Section 2 (Calculated Payment Breakdown with Completed & Pending grids and no edit/delete buttons).

---

### User Story 2 - Reliable Live Pending Recalculation on Payment Changes (Priority: P1)

As a Finance Status Tracker user, I want adding, editing (changing amount or status between `Completed`, `Pending`, `Inprogress`), or deleting any row in **Loan Payment History** to immediately update both the **Completed** section and all four **Pending** fields (`Pending Principal Payment`, `Pending Interest Payment`, `Pending Total`, `Pending Transactions`) in real time, cleanly parsing numeric or formatted currency strings (`₹`, `,`) and comma-separated interest rates.

**Why this priority**: Ensures Pending balance, interest, total, and remaining tenure never go stale or `NaN` after payment mutations.

**Independent Test**: Add, edit (toggle status `Completed` <-> `Pending` and modify principal), and delete payment rows (including deleting all rows), verifying all four Completed and all four Pending fields recalculate immediately without a page reload.

**Acceptance Scenarios**:

1. **Given** formatted currency/numeric strings or comma-separated interest rates, **When** `computeVehicleLoanMetrics(loan, payments)` runs after any `POST`, `PUT`, or `DELETE`, **Then** `parseNumericValue()` strips `₹` and `,`, extracts the latest interest rate, and updates all Completed and Pending DOM elements immediately.

## Requirements *(mandatory)*

- **FR-001**: Add a themed `<hr class="loan-summary-divider" />` inside the Loan Summary card separating Section 1 (Stored Loan Details, `#vehicle-loan-edit-btn` scoped to Section 1's header) from Section 2 (`#vehicle-loan-calculated-section`, read-only Completed & Pending grids).
- **FR-002**: Add `parseNumericValue(val)` in `static/finance-status.js` stripping `,` and `₹` before numeric conversion, and use it across `computeVehicleLoanMetrics(loan, payments)` and `extractLatestAnnualRate(rateVal)`.
- **FR-003**: Ensure `loadVehicleLoan()`, `renderVehicleLoan()`, `renderVehicleLoanPayments()`, and every payment `POST`, `PUT`, and `DELETE` handler explicitly update state and invoke `renderVehicleLoanSummaryMetrics()` in real time without a page reload.

## Success Criteria *(mandatory)*

- **SC-001**: Section 1 and Section 2 are separated by a visible divider, with Edit scoped strictly to Section 1.
- **SC-002**: Every payment add, edit (amount or status), and delete immediately updates all Completed and Pending summary fields accurately.
