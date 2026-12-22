---

description: "Task list for Loan Summary Subsections & Pending Recalculation Fix"
---

# Tasks: Loan Summary Subsections & Pending Recalculation Fix

**Input**: Design documents from `/specs/054-vehicle-loan-sections-and-recalc/`
**Prerequisites**: `plan.md` (required), `spec.md` (required for user stories), `research.md`, `data-model.md`, `contracts/vehicle-loan-sections-ui.md`, `quickstart.md`

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., `US1`, `US2`)
- Include exact file paths in descriptions

## Phase 1: Visual Separation & Divider (User Story 1)

- [X] T001 [P] [US1] Wrap Section 1 (`#vehicle-loan-stored-section` with "Stored Loan Details" header + `#vehicle-loan-edit-btn` and `#vehicle-loan-grid`), add `<hr class="loan-summary-divider" />`, and wrap Section 2 (`#vehicle-loan-calculated-section` with "Calculated Payment Breakdown" header and Completed/Pending grids) inside `#tab-vehicle-loan`'s Loan Summary card in `static/finance-status.html`
- [X] T002 [P] [US1] Add `.loan-summary-divider` and `.loan-subsection-title` styling matching Light/Dark theme `--border` and `--muted` tokens in `static/finance-status.css`

## Phase 2: Live Recalculation Fix (User Story 2)

- [X] T003 [US2] Add `parseNumericValue(val)` (stripping `,` and `₹`) in `static/finance-status.js`, use it inside `computeVehicleLoanMetrics(loan, payments)`, and ensure `POST`, `PUT`, and `DELETE` payment handlers immediately update `vehicleLoanPayments` and call `renderVehicleLoanPayments()` + `renderVehicleLoanSummaryMetrics()` in addition to `await loadVehicleLoan()`

## Phase 3: Verification

- [X] T004 [US1] Extend `test_vehicle_loan_completed_pending_summary_and_payment_crud` in `tests/test_finance_status_ui.py` to assert `#vehicle-loan-stored-section`, `<hr class="loan-summary-divider" />`, `#vehicle-loan-calculated-section`, scoped `#vehicle-loan-edit-btn`, and `parseNumericValue`
- [X] T005 Run `tests.test_finance_status_ui` and `tests.test_vehicle_loan` and verify all pass
