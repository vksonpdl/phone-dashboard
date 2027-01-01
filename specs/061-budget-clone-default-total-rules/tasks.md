# Tasks: Budget Planner Clone Budget Default-Based Total Rules

**Input**: Design documents from `/specs/061-budget-clone-default-total-rules/`
**Prerequisites**: `plan.md`, `spec.md`, `research.md`, `data-model.md`, `quickstart.md`

## Phase 1: Backend & UI Implementation

- [x] T001 [US1] Update `clone_budget_items()` in `modules/budget_planner.py` so `isDefault == True` copies `Total` (`pendingAmount = total_amt`, `paidAmount = 0.0`) and `isDefault == False` sets `Total = 0.0`, `Paid = 0.0`, `Pending = 0.0`
- [x] T002 [P] [US1] Update Clone Budget confirmation prompt message in `static/finance-status.js` to reflect Default vs non-Default Total rules
- [x] T003 [P] [US1] Update `POST /api/v1/finance/budget-planner/clone` description in `docs/api.md`

## Phase 2: Verification

- [x] T004 [US1] Update `tests/test_budget_planner.py` to verify `Default = True` keeps `Total` and `Default = False` resets `Total = 0.0, Paid = 0.0, Pending = 0.0`
- [x] T005 Run `node --check static/finance-status.js` and `unittest` across `tests/test_budget_planner.py`, `tests/test_vehicle_loan.py`, and `tests/test_finance_status_ui.py`
