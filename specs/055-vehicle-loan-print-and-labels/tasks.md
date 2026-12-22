# Tasks: Vehicle Loan Print Action, Label Cleanup, and Payment Modal Auto-Interest

**Input**: Design documents from `/specs/055-vehicle-loan-print-and-labels/`
**Prerequisites**: `plan.md`, `spec.md`, `research.md`, `data-model.md`, `quickstart.md`

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Confirm target files and existing test baseline

- [x] T001 Verify Vehicle Loan tab HTML, CSS, and JS structure in `static/finance-status.html`, `static/finance-status.css`, and `static/finance-status.js`

---

## Phase 2: User Story 1 - Print Vehicle Loan Summary and Payment History (Priority: P1) 🎯 MVP

**Goal**: Add a Print button directly to the left of Refresh in the Vehicle Loan action bar and clean `@media print` styling.

**Independent Test**: Verify `#vehicle-loan-print-btn` sits directly before `#vehicle-loan-refresh-btn` in `static/finance-status.html`, triggers `window.print()`, and `@media print` hides navigation, tabs, action bars, modals, banners, and inactive panels.

### Implementation for User Story 1

- [x] T002 [P] [US1] Add `<button id="vehicle-loan-print-btn" class="btn" type="button">Print</button>` directly before `#vehicle-loan-refresh-btn` in `static/finance-status.html`
- [x] T003 [P] [US1] Add `@media print` rules hiding navigation, tabs, action bars, banners, modals, inactive tab panels, and payment action columns in `static/finance-status.css`
- [x] T004 [US1] Wire `vehicleLoanPrintBtn` click listener to `window.print()` in `static/finance-status.js`

---

## Phase 3: User Story 2 - Streamlined Loan Summary Section Header & Attribute Labels (Priority: P2)

**Goal**: Rename Section 1 heading to `Loan Details` and remove redundant `Completed ` / `Pending ` prefixes from Section 2 attribute labels.

**Independent Test**: Verify Section 1 heading reads `Loan Details` with the Edit button, and both Completed and Pending subsections in Section 2 display `Principal Payment`, `Interest Payment`, `Total`, and `Transactions`.

### Implementation for User Story 2

- [x] T005 [US2] Rename `Stored Loan Details` heading to `Loan Details` and remove `Completed ` / `Pending ` prefixes from the 8 Section 2 attribute labels in `static/finance-status.html`

---

## Phase 4: User Story 3 - Reordered Payment Fields & Automatic Interest Calculation in Modal (Priority: P3)

**Goal**: Reorder `#vl-pay-form` so `Principal Payment` sits directly above `Interest Payment`, and auto-compute `Interest Payment = Math.max(0, emiAmount - principalPayment).toFixed(2)` on `EMI Amount` or `Principal Payment` input while allowing manual override.

**Independent Test**: Verify `vl-pay-principal` precedes `vl-pay-interest` in `static/finance-status.html`, and `autoComputeVehicleLoanInterest()` updates `Interest Payment` on `input` events without overwriting manual edits.

### Implementation for User Story 3

- [x] T006 [US3] Reorder `vl-pay-principal` directly above `vl-pay-interest` inside `#vl-pay-form` in `static/finance-status.html`
- [x] T007 [US3] Implement `autoComputeVehicleLoanInterest()` and bind `input` listeners on `vlPayEmi` and `vlPayPrincipal` in `static/finance-status.js`

---

## Phase 5: Polish & Verification

**Purpose**: Add automated tests and run verification checks per `quickstart.md`

- [x] T008 [P] Add UI assertions for Print button placement, `Loan Details` heading, unprefixed Completed/Pending labels, and modal field ordering in `tests/test_finance_status_ui.py`
- [x] T009 [P] Add JS unit test coverage for `autoComputeVehicleLoanInterest` clamping and 2-decimal rounding in `tests/test_vehicle_loan.py`
- [x] T010 Run `node --check static/finance-status.js` and `unittest` across `tests/test_vehicle_loan.py` and `tests/test_finance_status_ui.py`

---

## Dependencies & Execution Order

- **US1 (P1)**: `T002`, `T003` can run in parallel; `T004` wires JS handler.
- **US2 (P2)**: `T005` updates HTML labels in `static/finance-status.html` (independent of US1/US3).
- **US3 (P3)**: `T006` updates HTML modal order; `T007` adds JS auto-interest calculation.
- **Polish**: `T008` and `T009` can run in parallel after implementation; `T010` runs final verification.
