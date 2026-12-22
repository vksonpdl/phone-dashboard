# Feature Specification: Loan Payment History & Universal Table Sorting

**Feature Branch**: `052-vehicle-loan-payments-and-sorting`

**Created**: 2026-12-22

**Status**: Draft

**Access-Control Classification**: `Login Required: Yes` (Protected Finance Status Tracker Vehicle Loan tab and `/api/v1/finance/vehicle-loan/payments` endpoints; enforces `@finance_auth_required` session + CSRF and Bearer token protections)

**Input**: User description: "Enhance the Vehicle Loan tab of the Finance Status Tracker in the Patoli MotoHub Flask application with a new Loan Payment History feature (pop-up modal entry, encrypted database storage, versioned /api/v1/finance/... endpoints, and sortable table), roll out interactive column-header sorting to existing Finance Status Tracker tables, and codify client-side column-header sorting as a mandatory standard in the project constitution."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Add Loan Payment Details Modal & Encrypted Storage (Priority: P1)

As a Finance Status Tracker user, I want an **Add Loan Payment Details** button positioned directly to the left of **Refresh** on the Vehicle Loan tab that opens a responsive pop-up modal pre-filling **Payment Date** with today's date (`YYYY-MM-DD`) and **EMI Amount** with the current Loan Summary's **Monthly EMI**, allowing me to record Interest Payment, Principal Payment, Status (`Completed`, `Pending`, `Inprogress`), and optional Notes encrypted at rest via `/api/v1/finance/vehicle-loan/payments`.

**Why this priority**: Enables tracking individual EMI installments with encrypted persistence and seamless pre-filled entry.

**Independent Test**: Open `/finance` -> **Vehicle Loan**, verify **Add Loan Payment Details** sits immediately to the left of **Refresh**, click it to open `#vehicle-loan-payment-modal` with today's date and Monthly EMI pre-filled, submit a valid payment (confirming via confirmation modal), verify `emi_amount`, `interest_payment`, `principal_payment`, and `notes` are stored as Fernet `gAAAAA...` ciphertext in `vehicle_loan_payments`, and verify the **Loan Payment History** table refreshes immediately.

**Acceptance Scenarios**:

1. **Given** an authenticated user is on the Vehicle Loan tab, **When** clicking **Add Loan Payment Details** (left of **Refresh**), **Then** the responsive pop-up modal opens with `Payment Date` defaulted to today (`YYYY-MM-DD`), `EMI Amount` pre-filled from Loan Summary's `monthlyEmi` (if available), `Interest Payment`, `Principal Payment`, `Status` (`Completed`, `Pending`, `Inprogress`), and optional `Notes`.
2. **Given** the user submits valid payment details (with confirmation dialog and `X-CSRFToken`), **When** `POST /api/v1/finance/vehicle-loan/payments` succeeds, **Then** sensitive columns are encrypted at rest, the modal closes and resets, a success banner appears, and the **Loan Payment History** table refreshes dynamically.

---

### User Story 2 - Sortable Loan Payment History & Existing Tables Rollout (Priority: P1)

As a Finance Status Tracker user, I want the **Loan Payment History** table (defaulting to `Payment Date` ascending) and existing tables (**Gold Purchase Details** on Gold Purchase tab and **Records for Selected Period** on Finance Summary Updater tab) to support type-aware clickable column-header sorting with ascending (`▲`) / descending (`▼`) toggle indicators, so dates sort chronologically, currency/numeric columns sort numerically, and text/status columns sort case-insensitively.

**Why this priority**: Delivers consistent, accurate sorting across all Finance Status Tracker tables.

**Independent Test**: Inspect **Loan Payment History** (directly below Loan Summary), **Gold Purchase Details**, and **Records for Selected Period**, click any column header to sort ascending (`▲`) and click again to toggle descending (`▼`), confirming chronological date order, numeric currency order, and case-insensitive text order.

**Acceptance Scenarios**:

1. **Given** payment records exist in **Loan Payment History**, **When** the table renders initially, **Then** rows are sorted by `Payment Date` ascending (`▲`) and clicking any header toggles ascending/descending with visible `▲` / `▼` indicators.
2. **Given** the user visits **Gold Purchase Details** or **Records for Selected Period**, **When** clicking any sortable column header, **Then** rows sort with type-aware comparison and toggle `▲` / `▼` indicators.

---

### User Story 3 - Constitution & API Documentation Synchronization (Priority: P2)

As a Patoli MotoHub maintainer, I want `.specify/memory/constitution.md` updated to mandate type-aware clickable column-header sorting for all UI data tables across existing and future modules, and `docs/api.md` updated with the secured `/api/v1/finance/vehicle-loan/payments` endpoints.

**Why this priority**: Enforces sorting consistency across future features and keeps API documentation accurate per Constitution Principle VI.

**Independent Test**: Inspect `.specify/memory/constitution.md` for the new table-sorting principle and `docs/api.md` for `GET` and `POST /api/v1/finance/vehicle-loan/payments` marked `Secured`.

### Edge Cases

- What happens when `Notes` is omitted or empty? Optional `notes` stores `""` (or encrypted `""`), returning `""` on read.
- What happens if `status` is outside `Completed`, `Pending`, `Inprogress`? Backend returns HTTP `400` JSON validation error.
- What happens if decryption fails on a payment row? Raises `DecryptionError` -> HTTP `500` JSON without exposing secrets or plaintext.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Add `#vehicle-loan-add-payment-btn` ("+ Add Loan Payment Details") directly to the left of `#vehicle-loan-refresh-btn` ("Refresh") in `#tab-vehicle-loan`.
- **FR-002**: Add `#vehicle-loan-payment-modal` supporting Close (`×`), Cancel, Escape, backdrop click, form/banner reset, confirmation dialog, and pre-filling `Payment Date` (today `YYYY-MM-DD`) and `EMI Amount` (from `vehicleLoanCache.monthlyEmi` if positive).
- **FR-003**: Create `vehicle_loan_payments` table (`id`, `payment_date`, `emi_amount`, `interest_payment`, `principal_payment`, `status` constrained to `Completed`/`Pending`/`Inprogress`, `notes`, `created_at`, `updated_at`) auto-initialized on connection, encrypting `emi_amount`, `interest_payment`, `principal_payment`, and `notes` via `finance_crypto`.
- **FR-004**: Expose `GET` and `POST /api/v1/finance/vehicle-loan/payments` in `modules/vehicle_loan.py` protected by `@finance_auth_required`, returning HTTP `500` JSON on `DecryptionError` and `400` JSON on invalid inputs; document both in `docs/api.md`.
- **FR-005**: Render the **Loan Payment History** table directly below **Loan Summary** in `#tab-vehicle-loan` (default `paymentDate` ascending) with type-aware clickable column-header sorting (`▲` / `▼`).
- **FR-006**: Roll out type-aware clickable column-header sorting (`▲` / `▼`) to **Gold Purchase Details** and **Records for Selected Period**.
- **FR-007**: Update `.specify/memory/constitution.md` with Principle **XIV. Mandatory Type-Aware Table Sorting**.

### Key Entities *(include if feature involves data)*

- **Vehicle Loan Payment (`vehicle_loan_payments`)**: Installment record (`paymentDate`, encrypted `emiAmount`, encrypted `interestPayment`, encrypted `principalPayment`, `status` in `Completed`/`Pending`/`Inprogress`, encrypted `notes`).

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Clicking **Add Loan Payment Details** opens the pre-filled modal, saves encrypted payment fields via `/api/v1/finance/vehicle-loan/payments`, closes, and updates **Loan Payment History**.
- **SC-002**: **Loan Payment History** (defaulting to `Payment Date` ascending), **Gold Purchase Details**, and **Records for Selected Period** all sort accurately by date, number, and case-insensitive text with `▲`/`▼` indicators.
- **SC-003**: `.specify/memory/constitution.md` and `docs/api.md` are updated cleanly.
