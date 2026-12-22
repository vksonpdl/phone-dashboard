# Phase 0 Research: Vehicle Loan Tab & Gold Modal Defaults

## Decisions

### 1. Singleton `vehicle_loan_details` Table & Encrypted Columns
- **Decision**: Model `vehicle_loan_details` as a singleton (`id INTEGER PRIMARY KEY CHECK (id = 1)`) matching `gold_scheme_summary`, with `borrower_name`, `loan_account_no`, `branch_ifsc`, `sanction_amount`, and `monthly_emi` stored as `TEXT` Fernet ciphertext (`gAAAAA...`), and `vehicle_details`, `sanction_date`, `interest_rate`, `loan_tenure`, `first_installment_date` stored cleanly alongside `updated_at`.
- **Rationale**: Matches `gold_scheme_summary` singleton pattern, satisfies all 10 required fields, and encrypts all sensitive borrower/account/branch/monetary fields with `modules/finance_crypto.py`.

### 2. Edit-Only Modal & Zero Delete Exposure
- **Decision**: Expose `GET /api/v1/finance/vehicle-loan` and `PUT`/`POST /api/v1/finance/vehicle-loan` in `modules/vehicle_loan.py` (no `DELETE` route). In `static/finance-status.html`, render an Edit button (`#vehicle-loan-edit-btn`) that opens `#vehicle-loan-modal` pre-populated with current values, wired via `setupModalDialog(...)` and `requestConfirmation(...)`.
- **Rationale**: Ensures accidental deletion is impossible in both UI and API.

### 3. Add Gold Purchase Modal Defaults
- **Decision**: Compute local `YYYY-MM-DD` in `localTodayIsoDate()` and update `resetGoldAddForm()` in `static/finance-status.js` to set `goldAddDate.value = localTodayIsoDate()` and `goldAddAmount.value = "12000"`, then call `syncAddWeightPreview()`.
- **Rationale**: Since `setupModalDialog` calls `onReset` both on `open()` and `close()`, both initial open and post-reset/close-reopen automatically pre-fill today's date and `12000`.
