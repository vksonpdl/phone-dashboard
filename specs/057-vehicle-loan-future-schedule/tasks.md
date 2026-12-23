# Tasks: Vehicle Loan Dynamic Future Schedule & One-Click Insert

**Input**: Design documents from `/specs/057-vehicle-loan-future-schedule/`
**Prerequisites**: `plan.md`, `spec.md`, `research.md`, `data-model.md`, `quickstart.md`

## Phase 1: Setup (Shared Infrastructure)

- [x] T001 Inspect `computeProjectedLastEmiDate()`, `renderVehicleLoanPayments()`, and `openEditVehicleLoanPaymentModal()` in `static/finance-status.js`

---

## Phase 2: User Story 1 - Dynamic Future Amortization Schedule Generation (Priority: P1) 🎯 MVP

**Goal**: Generate non-persisted future monthly installments in memory with `Pending` status, `Future Payment` notes, `YYYY-MM-10` dates, fixed Monthly EMI (lower final payoff EMI when balance < full EMI), and reducing-balance Interest/Principal splits.

- [x] T002 [US1] Extract shared `resolveVehicleLoanAnchorYearMonth(loan, payments)` and `addMonthsToYearMonth10(anchorYear, anchorMonth, offsetMonths)` helpers in `static/finance-status.js`
- [x] T003 [US1] Implement `generateProjectedVehicleLoanPayments(loan, payments)` in `static/finance-status.js` returning in-memory projected rows (`isProjected: true`, `isFirstProjected: idx === 0`, `status: "Pending"`, `notes: "Future Payment"`)

---

## Phase 3: User Story 2 & 3 - Insert Button Visibility & Insert Review Pop-Up Modal (Priority: P2/P3)

**Goal**: Render `Insert` exclusively on the first projected row, render no action buttons on subsequent projected rows, and open the review modal pre-filled with `Status = Completed` and empty `Notes`.

- [x] T004 [US2] Update `renderVehicleLoanPayments()` in `static/finance-status.js` to append `[...vehicleLoanPayments, ...projected]` for sorting/rendering, keep `Edit`/`Delete` for persisted rows, render `Insert` only when `p.isProjected && p.isFirstProjected`, and render no action buttons on other projected rows
- [x] T005 [US3] Add `openInsertProjectedPaymentModal(p)` in `static/finance-status.js` opening `#vl-pay-modal` in create mode pre-populated with `paymentDate`, `emiAmount`, `principalPayment`, `interestPayment`, `status = "Completed"`, and `notes = ""`

---

## Phase 4: Polish & Verification

- [x] T006 [P] Add JS unit tests in `tests/test_vehicle_loan.py` covering `generateProjectedVehicleLoanPayments()` (reducing balance, final partial EMI, prepayment exclusion, `isFirstProjected`, zero pending)
- [x] T007 [P] Add UI/JS assertions in `tests/test_finance_status_ui.py` for `generateProjectedVehicleLoanPayments`, `Insert` button, and `openInsertProjectedPaymentModal`
- [x] T008 Run `node --check static/finance-status.js` and `unittest` across `tests/test_vehicle_loan.py` and `tests/test_finance_status_ui.py`
