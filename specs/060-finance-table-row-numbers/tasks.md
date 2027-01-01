# Tasks: Sequential Row Numbering & Detailed Plan Header Rename

**Input**: Design documents from `/specs/060-finance-table-row-numbers/`
**Prerequisites**: `plan.md`, `spec.md`, `research.md`, `data-model.md`, `quickstart.md`

## Phase 1: UI Markup (`static/finance-status.html`)

- [x] T001 [P] [US1] Rename `Detailed Plan Table` heading to `Detailed Plan` and add `<th>#</th>` as the first column of `#bp-detail-table` in `static/finance-status.html`
- [x] T002 [P] [US2] Add `<th>#</th>` as the first column of `#vehicle-loan-payments-table` in `static/finance-status.html`

---

## Phase 2: Render Logic (`static/finance-status.js`)

- [x] T003 [US1] Update `renderBudgetDetails()` in `static/finance-status.js` to prepend sequential row number `<td>` (`idx + 1`) and update empty-state `colSpan` to `9`
- [x] T004 [US2] Update `renderVehicleLoanPayments()` in `static/finance-status.js` to prepend sequential row number `<td>` (`idx + 1`) across persisted and projected rows and update empty-state `colSpan` to `8`

---

## Phase 3: Verification

- [x] T005 Update `tests/test_finance_status_ui.py` to assert `Detailed Plan` heading, `#` first column in both tables, and sequential row-number rendering
- [x] T006 Run `node --check static/finance-status.js` and `unittest` across `tests/test_finance_status_ui.py`, `tests/test_budget_planner.py`, and `tests/test_vehicle_loan.py`
