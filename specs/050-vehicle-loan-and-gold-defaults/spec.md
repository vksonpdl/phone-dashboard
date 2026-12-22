# Feature Specification: Vehicle Loan Tab & Gold Modal Defaults

**Feature Branch**: `050-vehicle-loan-and-gold-defaults`

**Created**: 2026-12-22

**Status**: Draft

**Access-Control Classification**: `Login Required: Yes` (Protected Finance Status Tracker UI tab and `/api/v1/finance/vehicle-loan` endpoints; enforces `@finance_auth_required` session + CSRF and Bearer token protections)

**Input**: User description: "Add a new Vehicle Loan tab to the Finance Status Tracker in the Patoli MotoHub Flask application—complete with database storage, encryption at rest, versioned /api/v1/finance/... endpoints, and UI—alongside default field enhancements to the Add Gold Purchase pop-up modal on the Gold Purchase tab."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Vehicle Loan Tab & Edit-Only Loan Summary Table (Priority: P1)

As a Finance Status Tracker user, I want a **Vehicle Loan** tab displaying a clean Loan Summary Table with all 10 loan details (Borrower Name, Loan Account No, Vehicle Details, Branch / IFSC, Sanction Date, Sanction Amount, Interest Rate (p.a.), Loan Tenure, Monthly EMI, First Installment Date) and an Edit button opening a responsive pop-up modal (creating or updating the record), with no Delete button anywhere, so I can view and maintain my vehicle loan details safely.

**Why this priority**: Provides dedicated tracking for the vehicle loan inside the protected Finance Status Tracker without risk of accidental deletion.

**Independent Test**: Open `/finance` while logged in, switch to the **Vehicle Loan** tab, verify all 10 fields render in the Loan Summary Table with an Edit button and zero Delete buttons, click Edit to open the pre-populated modal, update fields and confirm, and verify the table refreshes dynamically without a page reload.

**Acceptance Scenarios**:

1. **Given** an authenticated user opens the Finance Status Tracker, **When** switching to the **Vehicle Loan** tab, **Then** a Loan Summary Table displays all 10 required fields with an Edit button and zero Delete buttons.
2. **Given** the user clicks Edit on the Loan Summary Table, **When** the pop-up modal opens, **Then** it is pre-populated with existing loan details (or blank defaults if none exist yet), supports Close ("X"), Cancel, Escape, and backdrop dismissal, and saves via confirmation dialog + `X-CSRFToken`.

---

### User Story 2 - Vehicle Loan Storage, Fernet Encryption & Secured APIs (Priority: P1)

As a Finance Status Tracker user or API client, I want Vehicle Loan details persisted in `vehicle_loan_details` (auto-initialized on startup if missing), sensitive fields (`borrower_name`, `loan_account_no`, `branch_ifsc`, `sanction_amount`, `monthly_emi`) encrypted at rest with `cryptography.fernet`, and exposed exclusively via secured `/api/v1/finance/vehicle-loan` (`GET`, `PUT`/`POST`, no `DELETE`) endpoints documented in `docs/api.md`.

**Why this priority**: Ensures consistent field-level encryption at rest, authentication/CSRF parity, and API inventory compliance.

**Independent Test**: Call `GET` and `PUT`/`POST` on `/api/v1/finance/vehicle-loan` with Bearer auth (and without auth to confirm `401`), inspect stored DB columns to verify Fernet `gAAAAA...` ciphertext on sensitive fields, verify `DELETE` returns `405` / is not exposed, and verify invalid ciphertext returns HTTP 500 JSON.

**Acceptance Scenarios**:

1. **Given** an unauthenticated request to `/api/v1/finance/vehicle-loan`, **When** called, **Then** it returns HTTP 401 JSON.
2. **Given** an authenticated `PUT` or `POST` to `/api/v1/finance/vehicle-loan`, **When** saved, **Then** `borrower_name`, `loan_account_no`, `branch_ifsc`, `sanction_amount`, and `monthly_emi` are stored as Fernet ciphertext (`gAAAAA...`) in `vehicle_loan_details`, and `GET` returns decrypted typed values.
3. **Given** a `DELETE` request to `/api/v1/finance/vehicle-loan`, **When** called, **Then** no delete endpoint exists (HTTP 405 Method Not Allowed).

---

### User Story 3 - Add Gold Purchase Modal Defaults (Priority: P2)

As a Finance Status Tracker user recording a gold purchase, I want the **Add Gold Purchase** pop-up modal to pre-fill **Purchase Date** with today's local date (`YYYY-MM-DD`) and **Purchase Amount** with `12000` every time it opens or resets, so that typing a Gold Rate immediately calculates the live Weight (g) preview.

**Why this priority**: Streamlines recurring monthly gold purchases of ₹12,000.

**Independent Test**: Open the **Add Gold Purchase** modal on the Gold Purchase tab, verify Purchase Date equals today's local `YYYY-MM-DD` and Purchase Amount equals `12000`, type a positive Gold Rate (e.g., `7500`), and verify Weight (g) previews `1.6000 g` immediately.

**Acceptance Scenarios**:

1. **Given** the user opens (or resets/closes and reopens) the Add Gold Purchase modal, **When** rendered, **Then** Purchase Date is pre-filled with the current local date (`YYYY-MM-DD`) and Purchase Amount is pre-filled with `12000`.
2. **Given** Purchase Amount is `12000` and the user enters Gold Rate `7500`, **When** typing, **Then** the live Weight (g) preview updates immediately to `1.6000 g`.

### Edge Cases

- What happens when `vehicle_loan_details` has no rows yet? `GET /api/v1/finance/vehicle-loan` returns `200` with empty/null defaults for the 10 fields, and `PUT`/`POST` upserts row `id = 1`.
- What happens if decryption fails on a Vehicle Loan field? Raises `DecryptionError` and returns HTTP 500 JSON without exposing raw ciphertext or secrets.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Add a **Vehicle Loan** tab (`#tab-vehicle-loan`) to `static/finance-status.html` displaying a Loan Summary Table with all 10 fields: `Borrower Name`, `Loan Account No`, `Vehicle Details`, `Branch / IFSC`, `Sanction Date`, `Sanction Amount`, `Interest Rate (p.a.)`, `Loan Tenure`, `Monthly EMI`, `First Installment Date`.
- **FR-002**: Provide an Edit button opening a responsive edit modal (`#vehicle-loan-modal`) supporting Close (`×`), Cancel, Escape, backdrop dismissal, confirmation dialog, session auth + `X-CSRFToken`, and safe `setBanner`/`clearBanner` handling, with NO Delete option in UI or API.
- **FR-003**: Create `modules/vehicle_loan.py` blueprint with `/api/v1/finance/vehicle-loan` (`GET`, `PUT`, `POST` — no `DELETE`), protected by `@finance_auth_required`, auto-initializing `vehicle_loan_details` on startup/connection.
- **FR-004**: Encrypt `borrower_name`, `loan_account_no`, `branch_ifsc`, `sanction_amount`, and `monthly_emi` at rest using `modules/finance_crypto.py` (`encrypt_value` / `decrypt_value`), raising explicit HTTP 500 JSON errors on decryption failure.
- **FR-005**: Document `/api/v1/finance/vehicle-loan` in `docs/api.md` (method, path, `Secured` tier, usage).
- **FR-006**: Update the Add Gold Purchase modal (`resetGoldAddForm()` / `openGoldAddModal()`) in `static/finance-status.js` to pre-fill Purchase Date with today's local `YYYY-MM-DD` date and Purchase Amount with `12000`, triggering live Weight (g) calculation when Gold Rate is entered.

### Key Entities *(include if feature involves data)*

- **Vehicle Loan Details (`vehicle_loan_details`)**: Singleton (`id = 1`) holding borrower, account, vehicle, branch/IFSC, sanction, rate, tenure, EMI, and first installment date.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: The Vehicle Loan tab renders all 10 fields, supports modal editing with zero Delete options, and persists encrypted sensitive fields in `vehicle_loan_details`.
- **SC-002**: `/api/v1/finance/vehicle-loan` enforces `@finance_auth_required`, rejects `DELETE`, encrypts/decrypts cleanly, and is listed in `docs/api.md`.
- **SC-003**: Opening/resetting the Add Gold Purchase modal pre-fills today's local date and `12000`, updating Weight (g) live on Gold Rate input.
