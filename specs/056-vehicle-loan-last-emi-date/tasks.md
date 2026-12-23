# Tasks: Vehicle Loan Projected Last EMI Date in Pending Transactions

**Input**: Design documents from `/specs/056-vehicle-loan-last-emi-date/`
**Prerequisites**: `plan.md`, `spec.md`, `research.md`, `data-model.md`, `quickstart.md`

## Phase 1: Setup (Shared Infrastructure)

- [x] T001 Inspect `computeVehicleLoanMetrics()` and `renderVehicleLoanSummaryMetrics()` in `static/finance-status.js`

---

## Phase 2: User Story 1 & 2 - Projected Last EMI Date Calculation, Prepayment Exclusion & Fallback (Priority: P1/P2) 🎯 MVP

**Goal**: Compute `pendingLastEmiDate` (`YYYY-MM-10`) from the latest `Completed` payment with positive non-null `interestPayment` (or fallback `firstInstallmentDate` minus 1 month) plus `pendingTx` months, and render `<pendingTx> (Last EMI: YYYY-MM-10)` in `#vl-pend-tx` when `pendingTx > 0`.

### Implementation

- [x] T002 [US1] Add `computeProjectedLastEmiDate(loan, payments, pendingTx)` helper in `static/finance-status.js` handling anchor selection (`status === "Completed"` and positive non-null `interestPayment`), `firstInstallmentDate - 1 month` fallback, year-boundary month addition, and fixed `-10` day formatting
- [x] T003 [US1] Return `pendingLastEmiDate` from `computeVehicleLoanMetrics(loan, payments)` in `static/finance-status.js` (returning `null` when `pendingTx == null` or `pendingTx <= 0`)
- [x] T004 [US3] Update `renderVehicleLoanSummaryMetrics()` in `static/finance-status.js` so `#vl-pend-tx` renders `${m.pendingTx} (Last EMI: ${m.pendingLastEmiDate})` when `m.pendingTx > 0 && m.pendingLastEmiDate`, `0` when `m.pendingTx === 0`, and `--` when `m.pendingTx == null`

---

## Phase 3: Polish & Verification

- [x] T005 Add JS unit tests in `tests/test_vehicle_loan.py` covering regular EMI anchor + year rollover, prepayment exclusion (`null`, `""`, `undefined`, `0` interest), `firstInstallmentDate - 1 month` fallback, and `pendingTx === 0`
- [x] T006 Run `node --check static/finance-status.js` and `unittest` across `tests/test_vehicle_loan.py` and `tests/test_finance_status_ui.py`
