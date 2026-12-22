# Feature Specification: Vehicle Loan Completed/Pending Summary & Payment Row CRUD

**Feature Branch**: `053-vehicle-loan-summary-and-payment-crud`

**Created**: 2026-12-22

**Status**: Draft

**Access-Control Classification**: `Login Required: Yes` (Protected Finance Status Tracker Vehicle Loan tab and `/api/v1/finance/vehicle-loan/payments/<payment_id>` endpoints; enforces `@finance_auth_required`)

**Input**: User description: "Enhance the Vehicle Loan tab of the Finance Status Tracker in the Patoli MotoHub Flask application by adding real-time Completed and Pending financial summary sections to the Loan Summary card (computed from the Loan Summary terms and Loan Payment History records) and adding Edit and Delete capabilities to every row in the Loan Payment History table."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Completed & Pending Subsections in Loan Summary (Priority: P1)

As a Finance Status Tracker user viewing the **Vehicle Loan** tab, I want **Completed** (`Completed Principal Payment`, `Completed Interest Payment`, `Completed Total`, `Completed Transactions`) and **Pending** (`Pending Principal Payment`, `Pending Interest Payment`, `Pending Total`, `Pending Transactions`) subsections inside the Loan Summary card computed in real time from Loan Summary terms (supporting comma-separated Interest Rate (p.a.) values by extracting the latest rate) and Completed payment records via fixed-EMI reducing-balance amortization, so I always know my exact remaining balance, tenure, and interest.

**Why this priority**: Gives immediate financial visibility into paid vs. remaining loan obligations without manual spreadsheet calculations.

**Independent Test**: Populate Loan Summary (including comma-separated rates like `"8.5, 9.0"`) and Loan Payment History (with `Completed`, `Pending`, and `Inprogress` rows), verify Completed totals include only `Status == "Completed"` rows, and verify Pending Principal, reducing-balance Pending Interest, Pending Total, and Pending Transactions match exact month-by-month amortization.

**Acceptance Scenarios**:

1. **Given** Loan Payment History contains `Completed`, `Pending`, and `Inprogress` records, **When** rendering the Loan Summary card, **Then** the **Completed** section sums only `Status == "Completed"` rows for `Completed Principal Payment`, `Completed Interest Payment`, `Completed Total`, and `Completed Transactions`.
2. **Given** Loan Summary has `Sanction Amount`, `Monthly EMI`, and single or comma-separated `Interest Rate (p.a.)` (e.g., `"8.5, 8.75, 9.0"`), **When** rendering the **Pending** section, **Then** the latest (last) numeric annual rate is extracted (`r_monthly = (r_annual / 100) / 12`), `Pending Principal Payment = max(0, Sanction Amount - Completed Principal Payment)`, and month-by-month reducing-balance amortization computes `Pending Transactions`, `Pending Interest Payment`, and `Pending Total` (capped safely at 600 months if `EMI <= balance * r_monthly`).

---

### User Story 2 - Edit & Delete Actions on Loan Payment History Rows (Priority: P1)

As a Finance Status Tracker user, I want **Edit** and **Delete** buttons on every row of the **Loan Payment History** table (while keeping Loan Summary itself edit-only with no delete option), backed by secured `PUT` and `DELETE /api/v1/finance/vehicle-loan/payments/<payment_id>` endpoints with Fernet encryption at rest, so I can correct or remove individual installment entries and see both the table (preserving active sort order) and the Completed/Pending summaries update immediately.

**Why this priority**: Enables full lifecycle management of installment entries with automatic summary recalculation.

**Independent Test**: Click **Edit** on a payment row to open the pre-populated modal, save changes via `PUT /api/v1/finance/vehicle-loan/payments/<id>`, verify DB ciphertext and UI refresh; click **Delete** on a row, confirm in the dialog to call `DELETE /api/v1/finance/vehicle-loan/payments/<id>`, and verify row removal and Completed/Pending recalculation.

**Acceptance Scenarios**:

1. **Given** a row in **Loan Payment History**, **When** clicking **Edit**, **Then** the Loan Payment Details modal opens pre-populated with that row's values and saves via `PUT /api/v1/finance/vehicle-loan/payments/<id>` with Fernet encryption and `X-CSRFToken`.
2. **Given** a row in **Loan Payment History**, **When** clicking **Delete** and confirming, **Then** `DELETE /api/v1/finance/vehicle-loan/payments/<id>` deletes the row and refreshes the table (preserving sort order) and Completed/Pending summaries.

### Edge Cases

- What happens if `Pending Principal Payment == 0`? `Pending Transactions = 0` and `Pending Interest Payment = 0`.
- What happens if `Monthly EMI <= balance * r_monthly`? The amortization loop stops safely with a clear warning/estimate rather than looping infinitely.
- What happens if `Sanction Amount` or `Monthly EMI` is missing/uninitialized? Pending fields display `--` cleanly without `NaN`.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Extend the Loan Summary card in `static/finance-status.html` with **Completed** (`Completed Principal Payment`, `Completed Interest Payment`, `Completed Total`, `Completed Transactions`) and **Pending** (`Pending Principal Payment`, `Pending Interest Payment`, `Pending Total`, `Pending Transactions`) subsections matching `.gold-scheme-grid` / `.gold-scheme-field` styling.
- **FR-002**: Support single or comma-separated `Interest Rate (p.a.)` values (e.g., `"8.5, 8.75, 9.0"`) in both `modules/vehicle_loan.py` and `static/finance-status.js`, extracting the latest (last) numeric annual rate for `r_monthly = (r_annual / 100) / 12`.
- **FR-003**: Compute exact month-by-month fixed-EMI reducing-balance amortization in `static/finance-status.js` (cap 600 months, handling `EMI <= balance * r_monthly` safely) and update both Completed and Pending sections whenever loan summary or payment rows change.
- **FR-004**: Add `PUT /api/v1/finance/vehicle-loan/payments/<int:payment_id>` and `DELETE /api/v1/finance/vehicle-loan/payments/<int:payment_id>` to `modules/vehicle_loan.py`, protected by `@finance_auth_required`, encrypting `emi_amount`, `interest_payment`, `principal_payment`, and `notes` on `PUT`, and returning `404` JSON if `payment_id` is not found.
- **FR-005**: Add **Edit** (opening the pre-filled payment modal) and **Delete** (with `requestConfirmation`) buttons to every row in **Loan Payment History** (keeping Loan Summary edit-only), preserving active sort order on refresh.
- **FR-006**: Document `PUT` and `DELETE /api/v1/finance/vehicle-loan/payments/<int:payment_id>` as **Secured** in `docs/api.md`.

### Key Entities *(include if feature involves data)*

- **Loan Summary Metrics (Computed)**: Client-side **Completed** totals and **Pending** reducing-balance amortization schedule derived from `vehicleLoanCache` and `vehicleLoanPayments`.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Completed and Pending summary metrics match exact sums and month-by-month fixed-EMI reducing-balance amortization, including comma-separated interest rates.
- **SC-002**: Every payment row supports Edit (`PUT`) and Delete (`DELETE`) with Fernet encryption, `@finance_auth_required`, confirmation dialog, and instant UI recalculation.
- **SC-003**: `docs/api.md` documents the new `PUT` and `DELETE` endpoints as `Secured`.
