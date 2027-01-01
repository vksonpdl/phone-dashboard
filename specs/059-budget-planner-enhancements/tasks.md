# Tasks: Budget Planner Enhancements

**Input**: Design documents from `/specs/059-budget-planner-enhancements/`
**Prerequisites**: `plan.md`, `spec.md`, `research.md`, `data-model.md`, `contracts/budget_planner_clone_api.md`, `quickstart.md`

## Phase 1: Backend Updates (`modules/budget_planner.py`)

- [x] T001 [US1] Remove `"Cash"` from `PAYMENT_TYPES`, add `is_default TEXT` column in `_ensure_schema()`, encrypt/decrypt `isDefault` (defaulting `NULL`/empty legacy rows to `False`) across `GET`/`POST`/`PUT` in `modules/budget_planner.py`
- [x] T002 [US2] Implement `POST /api/v1/finance/budget-planner/clone` in `modules/budget_planner.py` to clone missing categories (case-insensitive trimmed match) into `targetPeriod = sourcePeriod + 1 month` with `paidAmount = 0.0` and `pendingAmount = totalAmount`

---

## Phase 2: Frontend Updates (`static/finance-status.html`, `static/finance-status.css`, `static/finance-status.js`)

- [x] T003 [P] [US1] Update `static/finance-status.html`: add `Default` column immediately right of `Category` in `#bp-detail-table`, add `#bp-in-default` checkbox in `#bp-modal`, remove `"Cash"` option from `#bp-in-payment-type`, add `#bp-clone-btn` (`Clone Budget`) directly left of `#bp-add-btn`, and add `<tfoot id="bp-summary-foot">` to `#bp-summary-table`
- [x] T004 [P] [US3] Add `.bp-summary-total-row` footer styling in `static/finance-status.css`
- [x] T005 [US1] Update `static/finance-status.js`: render `Default` checkbox (`Yes`/`No`) cell in `renderBudgetDetails()`, wire `isDefault` in modal reset/open/submit, wire `#bp-clone-btn` with `requestConfirmation()` -> `POST /api/v1/finance/budget-planner/clone`, and render the `Total` footer row in `renderBudgetSummary()` with pending color coding

---

## Phase 3: Documentation & Verification

- [x] T006 [P] Document `POST /api/v1/finance/budget-planner/clone` and updated `isDefault` / `paymentType` behavior in `docs/api.md`
- [x] T007 [P] Update `tests/test_budget_planner.py` to test `"Cash"` rejection (`400`), `isDefault` encryption & legacy `NULL` fallback, and `/clone` duplicate skipping + year rollover
- [x] T008 [P] Update `tests/test_finance_status_ui.py` to assert `Default` column placement, `Clone Budget` button placement, removal of `"Cash"`, and Summary Table `Total` footer row
- [x] T009 Run `node --check static/finance-status.js` and `unittest` across `tests/test_budget_planner.py`, `tests/test_vehicle_loan.py`, and `tests/test_finance_status_ui.py`
