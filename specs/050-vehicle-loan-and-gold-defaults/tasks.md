---

description: "Task list for Vehicle Loan Tab & Gold Modal Defaults"
---

# Tasks: Vehicle Loan Tab & Gold Modal Defaults

**Input**: Design documents from `/specs/050-vehicle-loan-and-gold-defaults/`
**Prerequisites**: `plan.md` (required), `spec.md` (required for user stories), `research.md`, `data-model.md`, `contracts/vehicle-loan-api.md`, `quickstart.md`

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., `US1`, `US2`, `US3`)
- Include exact file paths in descriptions

## Phase 1: Setup & Baseline

- [X] T001 Verify existing `tests.test_finance_status_ui`, `tests.test_gold_purchase`, and `tests.test_finance_auth` baseline

---

## Phase 2: User Story 2 - Vehicle Loan Backend, Encryption & Secured APIs (Priority: P1) 🎯 MVP

- [X] T002 [P] [US2] Create `modules/vehicle_loan.py` blueprint (`/api/v1/finance/vehicle-loan`) with `GET` and `PUT`/`POST` (no `DELETE`), `@finance_auth_required`, auto-init of `vehicle_loan_details`, Fernet encryption/decryption (`borrower_name`, `loan_account_no`, `branch_ifsc`, `sanction_amount`, `monthly_emi`), validation, and JSON 500 error handling on `DecryptionError`
- [X] T003 [P] [US2] Document `GET` and `PUT`/`POST` `/api/v1/finance/vehicle-loan` as **Secured** (`@finance_auth_required`) in `docs/api.md`

---

## Phase 3: User Story 1 & 3 - Vehicle Loan UI Tab, Edit Modal & Gold Modal Defaults (Priority: P1/P2)

- [X] T004 [US1] Add **Vehicle Loan** tab button (`data-tab="vehicle-loan"`), `#tab-vehicle-loan` with Loan Summary Table (all 10 fields + Edit button, no Delete button), and `#vehicle-loan-modal` (Edit form with Close `×`, Cancel, `#vehicle-loan-modal-banner`) in `static/finance-status.html`
- [X] T005 [US1] Wire `#tab-vehicle-loan` (`loadVehicleLoan()`, `renderVehicleLoan()`, `vehicleLoanModalCtrl = setupModalDialog(...)`, `requestConfirmation`, `X-CSRFToken`, `setBanner`/`clearBanner`) in `static/finance-status.js`
- [X] T006 [US3] Update `resetGoldAddForm()` in `static/finance-status.js` to pre-fill `#gold-add-date` with current local date (`YYYY-MM-DD`) and `#gold-add-amount` with `12000` and invoke `syncAddWeightPreview()` whenever the Add Gold Purchase modal opens or resets

---

## Phase 4: Verification & Polish

- [X] T007 [P] [US2] Create `tests/test_vehicle_loan.py` testing unauthenticated 401 JSON, Bearer/session CRUD (`GET`, `PUT`, `POST`), `DELETE` returning 405, Fernet `gAAAAA...` ciphertext at rest on sensitive fields, decrypted JSON responses, and `DecryptionError` returning HTTP 500 JSON
- [X] T008 [P] [US1] Update `tests/test_finance_status_ui.py` to test Vehicle Loan tab/10 fields/Edit modal/no-delete controls and Gold Purchase modal default `12000` + today's local date helpers
- [X] T009 Run `tests.test_vehicle_loan`, `tests.test_finance_status_ui`, `tests.test_gold_purchase`, `tests.test_finance_auth`, and `tests.test_finance_crypto_migration` and verify all pass
