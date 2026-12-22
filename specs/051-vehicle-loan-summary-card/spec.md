# Feature Specification: Vehicle Loan Summary Card Layout

**Feature Branch**: `051-vehicle-loan-summary-card`

**Created**: 2026-12-22

**Status**: Draft

**Access-Control Classification**: `Login Required: Yes` (Protected Finance Status Tracker Vehicle Loan tab; UI layout refactor only, reusing existing `/api/v1/finance/vehicle-loan` secured endpoint)

**Input**: User description: "Enhance the Loan Summary Table section inside the Vehicle Loan tab of the Finance Status Tracker in the Patoli MotoHub Flask application so its layout, visual hierarchy, and card/grid styling match the Scheme Summary section of the Gold Purchase tab."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Scheme-Summary-Style Card/Grid for Vehicle Loan (Priority: P1)

As a Finance Status Tracker user viewing the **Vehicle Loan** tab, I want the loan details presented in the same card/grid layout, header bar, typography, spacing, and responsive breakpoints as the **Scheme Summary** section in the **Gold Purchase** tab instead of a plain raw HTML table, with the **Edit** button integrated into the card header, so the interface feels unified and easy to scan on both desktop and mobile screens.

**Why this priority**: Eliminates visual inconsistency between tabs and improves readability on mobile and desktop.

**Independent Test**: Open `/finance` while logged in, switch to **Vehicle Loan**, verify the summary uses `.card.gold-scheme-card` / `.gold-scheme-header` / `.gold-scheme-grid` / `.gold-scheme-field` styling (not a raw HTML `<table>`), verify all 10 loan fields render with `--` when empty or formatted values when populated, click **Edit** in the card header to open `#vehicle-loan-modal`, save an update, and confirm the card updates immediately with zero Delete controls.

**Acceptance Scenarios**:

1. **Given** an authenticated user opens the **Vehicle Loan** tab, **When** viewing the Loan Summary section, **Then** it renders inside a summary card/grid matching the **Scheme Summary** section's header, label-value grid, typography, borders, and Light/Dark theme across desktop and mobile viewports.
2. **Given** the Vehicle Loan card is rendered, **When** inspecting all 10 fields (`Borrower Name`, `Loan Account No`, `Vehicle Details`, `Branch / IFSC`, `Sanction Date`, `Sanction Amount`, `Interest Rate (p.a.)`, `Loan Tenure`, `Monthly EMI`, `First Installment Date`), **Then** each field displays formatted values (currency `₹`, percentage `%`, dates, tenure) or `--` when uninitialized.
3. **Given** the user clicks the **Edit** button in the Loan Summary card header, **When** the pop-up modal opens and saves changes via `/api/v1/finance/vehicle-loan`, **Then** the card updates dynamically without a page reload and provides no Delete button or delete action.

### Edge Cases

- What happens when `vehicle_loan_details` is uninitialized/empty? All 10 fields display `--` cleanly inside the card/grid without broken layout.
- What happens on narrow mobile viewports? `.gold-scheme-grid` collapses cleanly to responsive columns matching Gold Purchase's Scheme Summary.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Replace the raw `<table>` inside `#tab-vehicle-loan` with a summary card matching `.card.gold-scheme-card`, `.gold-scheme-header`, `.gold-scheme-actions`, `.gold-scheme-grid`, and `.gold-scheme-field` (including `.gold-field-label` and `.gold-field-val`).
- **FR-002**: Move `#vehicle-loan-edit-btn` ("Edit") into `.gold-scheme-header` / `.gold-scheme-actions` inside the Loan Summary card (keeping `#vehicle-loan-refresh-btn` in the tab toolbar) and ensure zero Delete controls exist.
- **FR-003**: Preserve all 10 Vehicle Loan field IDs (`#vl-borrower-name`, `#vl-loan-account-no`, `#vl-vehicle-details`, `#vl-branch-ifsc`, `#vl-sanction-date`, `#vl-sanction-amount`, `#vl-interest-rate`, `#vl-loan-tenure`, `#vl-monthly-emi`, `#vl-first-installment-date`) and all `/api/v1/finance/vehicle-loan` modal/auth/CSRF/Fernet/banner behaviors.

### Key Entities *(include if feature involves data)*

- **Vehicle Loan Summary Card**: Visual card/grid presentation of the 10 existing `vehicle_loan_details` fields.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: The Vehicle Loan summary section uses the exact `.gold-scheme-card` / `.gold-scheme-grid` component styling with zero raw `<table>` markup.
- **SC-002**: All 10 fields render with proper formatting or `--` empty state, and modal Edit + live refresh work cleanly with zero Delete options.
