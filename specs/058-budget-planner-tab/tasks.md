# Tasks: Budget Planner Tab in Finance Status Tracker

**Input**: Design documents from `/specs/058-budget-planner-tab/`
**Prerequisites**: `plan.md`, `spec.md`, `research.md`, `data-model.md`, `contracts/budget_planner_api.md`, `quickstart.md`

## Phase 1: Setup & Backend API (Foundation)

- [x] T001 [US3] Create `modules/budget_planner.py` Flask Blueprint (`/api/v1/finance/budget-planner`) with `@finance_auth_required`, `budget_planner_items` auto-schema, Fernet encryption/decryption for `category`, `total_amount`, `paid_amount`, `pending_amount`, `payment_type`, `spend_type`, server-side validation (`YYYY-MM`, non-negative numbers, `Cash|Credit Card|Online Transaction`, `Investment|Expense`), and `GET`, `POST`, `PUT`, `DELETE` routes

---

## Phase 2: User Story 1 & 2 - Budget Planner Tab UI, Summary Table & Detailed Plan CRUD (Priority: P1/P2) 🎯 MVP

- [x] T002 [P] [US1] Add **Budget Planner** tab button, `#tab-budget-planner` panel (`Planner for` period `<select>`, Summary Table, Detailed Plan Table, `+ Add Budget Item` button), and Add/Edit Budget Item pop-up modal (`#bp-modal`) in `static/finance-status.html`
- [x] T003 [P] [US2] Add Pending status color-coding styles (`.bp-pending-due`, `.bp-pending-settled`) and print-friendly hiding for Budget Planner controls in `static/finance-status.css`
- [x] T004 [US1] Implement Budget Planner state, dynamic current/upcoming month `"Planner for"` selector, Summary Table grouping by `Type of Payment`, Detailed Plan Table CRUD (`GET`/`POST`/`PUT`/`DELETE` `/api/v1/finance/budget-planner`), live `Pending = Total - Paid` calculation, XSS-safe `textContent` rendering, and clickable column-header sorting on both tables in `static/finance-status.js`

---

## Phase 3: Polish, Documentation & Verification

- [x] T005 [P] Document all `/api/v1/finance/budget-planner` endpoints in `docs/api.md`
- [x] T006 [P] Create `tests/test_budget_planner.py` testing auth (`401`), Fernet encryption at rest, validation (`400`), `pendingAmount` computation, and CRUD lifecycle
- [x] T007 [P] Add UI & JS assertions for Budget Planner tab, `"Planner for"`, Summary Table, Detailed Plan Table, and sorting in `tests/test_finance_status_ui.py`
- [x] T008 Run `node --check static/finance-status.js` and `unittest` across `tests/test_budget_planner.py`, `tests/test_vehicle_loan.py`, and `tests/test_finance_status_ui.py`
