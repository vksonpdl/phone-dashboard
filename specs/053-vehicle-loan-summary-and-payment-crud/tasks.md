---

description: "Task list for Vehicle Loan Completed/Pending Summary & Payment Row CRUD"
---

# Tasks: Vehicle Loan Completed/Pending Summary & Payment Row CRUD

**Input**: Design documents from `/specs/053-vehicle-loan-summary-and-payment-crud/`
**Prerequisites**: `plan.md` (required), `spec.md` (required for user stories), `research.md`, `data-model.md`, `contracts/vehicle-loan-payments-crud-api.md`, `quickstart.md`

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., `US1`, `US2`)
- Include exact file paths in descriptions

## Phase 1: Backend Payment Row CRUD, Comma-Separated Interest Rates & Docs

- [X] T001 [P] [US2] Extend `modules/vehicle_loan.py` to support single or comma-separated `interestRate` strings (`TEXT` column + `ALTER COLUMN interest_rate TYPE TEXT` in `_ensure_schema`) and add secured `PUT` and `DELETE /api/v1/finance/vehicle-loan/payments/<int:payment_id>` routes with Fernet encryption, `404` handling, and strict `DecryptionError` (`500`)
- [X] T002 [P] [US2] Register `PUT` and `DELETE /api/v1/finance/vehicle-loan/payments/<int:payment_id>` as **Secured** (`@finance_auth_required`) in `docs/api.md`

---

## Phase 2: Frontend Completed/Pending Summary & Row Edit/Delete

- [X] T003 [US1] Update `static/finance-status.html` to add **Completed** (`Completed Principal Payment`, `Completed Interest Payment`, `Completed Total`, `Completed Transactions`) and **Pending** (`Pending Principal Payment`, `Pending Interest Payment`, `Pending Total`, `Pending Transactions`) subsections inside the Loan Summary card, change `#vl-in-interest-rate` to text input (supporting comma-separated rates like `8.5, 8.75, 9.0`), and add an `Actions` column to the **Loan Payment History** table
- [X] T004 [US1] Implement `extractLatestAnnualRate(rateVal)`, `computeVehicleLoanMetrics(loan, payments)` (fixed-EMI reducing-balance month-by-month amortization with 600-month cap and `EMI <= balance * r_monthly` guard), and `renderVehicleLoanSummaryMetrics()` in `static/finance-status.js`
- [X] T005 [US2] Add **Edit** (opening `#vehicle-loan-payment-modal` pre-filled for `PUT /api/v1/finance/vehicle-loan/payments/<id>`) and **Delete** (`requestConfirmation` + `DELETE /api/v1/finance/vehicle-loan/payments/<id>`) actions to every row in `renderVehicleLoanPayments()`, keeping Loan Summary edit-only and refreshing both the table (preserving sort order) and Completed/Pending metrics on every add/edit/delete

---

## Phase 3: Verification & Polish

- [X] T006 [P] [US2] Extend `tests/test_vehicle_loan.py` to test comma-separated `interestRate`, `PUT` and `DELETE /api/v1/finance/vehicle-loan/payments/<id>` (auth `401`, Fernet ciphertext, `404` on missing ID, `500` on `DecryptionError`)
- [X] T007 [P] [US1] Extend `tests/test_finance_status_ui.py` to verify Completed & Pending summary sections/IDs, `extractLatestAnnualRate`, `computeVehicleLoanMetrics`, and row Edit/Delete controls in `static/finance-status.html` and `static/finance-status.js`
- [X] T008 Run `tests.test_vehicle_loan`, `tests.test_finance_status_ui`, `tests.test_gold_purchase`, and `tests.test_finance_auth` and verify all pass
