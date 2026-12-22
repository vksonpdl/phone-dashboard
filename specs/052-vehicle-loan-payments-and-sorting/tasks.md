---

description: "Task list for Loan Payment History & Universal Table Sorting"
---

# Tasks: Loan Payment History & Universal Table Sorting

**Input**: Design documents from `/specs/052-vehicle-loan-payments-and-sorting/`
**Prerequisites**: `plan.md` (required), `spec.md` (required for user stories), `research.md`, `data-model.md`, `contracts/vehicle-loan-payments-api.md`, `quickstart.md`

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., `US1`, `US2`, `US3`)
- Include exact file paths in descriptions

## Phase 1: Governance & API Documentation (User Story 3)

- [X] T001 [P] [US3] Amend `.specify/memory/constitution.md` (v1.8.0 -> v1.9.0) adding Principle **XIV. Mandatory Type-Aware Table Sorting** requiring all UI data tables across existing and future modules to support clickable type-aware column-header sorting (`▲` / `▼`)
- [X] T002 [P] [US3] Register `GET` and `POST /api/v1/finance/vehicle-loan/payments` as **Secured** (`@finance_auth_required`) in `docs/api.md`

---

## Phase 2: Backend Loan Payment History (User Story 1)

- [X] T003 [US1] Extend `modules/vehicle_loan.py` to auto-create `vehicle_loan_payments`, validate `paymentDate`, `emiAmount > 0`, `interestPayment >= 0`, `principalPayment >= 0`, `status` in `("Completed", "Pending", "Inprogress")`, and optional `notes`, encrypt `emi_amount`, `interest_payment`, `principal_payment`, and `notes` via `finance_crypto`, and expose `GET` and `POST /api/v1/finance/vehicle-loan/payments`

---

## Phase 3: Frontend Modal, Payment History Table & Rollout Sorting (User Story 1 & 2)

- [X] T004 [US1] Update `static/finance-status.html` to add `#vehicle-loan-add-payment-btn` directly to the left of `#vehicle-loan-refresh-btn`, add the **Loan Payment History** sortable table directly below Loan Summary, add `#vehicle-loan-payment-modal` (Close `×`, Cancel, `#vl-pay-modal-banner`, 6 fields), and add `th.sortable` + `<span class="sort-ind"></span>` headers to **Gold Purchase Details** and **Records for Selected Period**
- [X] T005 [US1] Update `static/finance-status.js` to wire `#vehicle-loan-payment-modal` (defaulting Payment Date to today `YYYY-MM-DD` and EMI Amount from `vehicleLoanCache.monthlyEmi`), fetch/render **Loan Payment History** (default `paymentDate` ascending), and enable `sortRows` / `updateSortIndicators` on `loanPayments`, `gold`, and `updater` tables

---

## Phase 4: Verification & Polish

- [X] T006 [P] [US1] Extend `tests/test_vehicle_loan.py` to test `GET`/`POST /api/v1/finance/vehicle-loan/payments` auth (`401`), validation (`400`), Fernet `gAAAAA...` encryption at rest, decrypted JSON types, and `DecryptionError` (`500`)
- [X] T007 [P] [US2] Extend `tests/test_finance_status_ui.py` to verify `#vehicle-loan-add-payment-btn` sits left of `#vehicle-loan-refresh-btn`, `#vehicle-loan-payment-modal` fields/status enum, **Loan Payment History** below Loan Summary, and `th.sortable` headers on `loanPayments`, `gold`, and `updater` tables
- [X] T008 Run `tests.test_vehicle_loan`, `tests.test_finance_status_ui`, `tests.test_gold_purchase`, and `tests.test_finance_auth` and verify all pass
